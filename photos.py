#!/usr/bin/env python3
"""H2H Rugby · photos de joueurs (Wikidata + Wikimedia Commons).

But : mesurer combien de joueurs de l'appli peuvent recevoir automatiquement une photo
clairement autorisée, sans rien afficher d'incertain.

Règles (conditions lues le 28/12/2026) :
- Wikidata : données structurées sous CC0, sans obligation de crédit.
- Commons : chaque fichier a sa propre licence ; seules CC0, domaine public, CC BY et CC BY-SA
  sont retenues, avec l'auteur et la licence gardés pour le crédit affiché dans l'appli.
  Le lien direct vers les serveurs de Wikimedia est permis (« hotlinking »), licence respectée.
- Politique Wikimedia : User-Agent descriptif avec contact, une seule connexion, petite pause
  entre les requêtes, gzip, arrêt poli en cas de refus (429, Retry-After).
- Rapprochement : même nom ET même date de naissance = sûr. Nom seul : accepté seulement si un
  seul joueur de rugby porte ce nom dans tout Wikidata, que son âge colle avec les saisons
  jouées ET qu'un de ses clubs ou sélections dans Wikidata correspond à une équipe du joueur
  dans l'appli [toi, 29/12/2026 : option B]. Date de naissance différente, plusieurs homonymes
  ou club non confirmé : écarté.

Sorties :
- donnees/photos.json (chiffré, même code que le reste) : photo, auteur, licence par joueur ;
- rapport/photos.md : des chiffres et des noms de clubs, aucun nom de joueur.

Lancement : par la collecte (collecte.yml), une fois par semaine ; à chaque lancement manuel
de la collecte. Aucune clé nécessaire hormis CODE_TML.

1.2.0 (29/12/2026) : comparaison des noms de clubs tolérante à l'orthographe (pluriel, suffixe,
faute de frappe) ; liste des clubs non reconnus dans le rapport pour corriger à la main.
1.3.0 (29/12/2026) : d'après le rapport du 29/12, les écarts restants venaient surtout de
sélections nationales (joueur de « Romania » dont Wikidata ne donne que le club) et de clubs
renommés (« Green Warriors Tokatsu » / « NEC Green Rockets Tokatsu »). Ajouts : une sélection
de l'appli est confirmée par la nationalité sportive (P1532) ou la nationalité (P27) du joueur ;
deux noms de club qui partagent au moins deux mots significatifs (4 lettres et plus) sont
considérés comme le même club.
1.4.0 (30/12/2026) : couleurs officielles des clubs, lues dans Wikidata (propriété « couleur »,
P6364, et code couleur P465 ; CC0), pour colorer les écussons de l'appli à la place d'un logo
(les logos sont protégés). Écrit donnees/couleurs.json (chiffré). Un club n'est coloré que s'il
est retrouvé sans ambiguïté.
"""
import difflib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

import collecteur as C

VERSION = "1.4.0 du 30/12/2026"
INTERVALLE_JOURS = 7                                   # une recherche par semaine
UA = ("H2HRugbyPhotosBot/" + VERSION.split()[0] +
      " (https://github.com/denzelkurt-maker/h2h-rugby; usage personnel) python-urllib")
SPARQL = os.environ.get("WD_SPARQL", "https://query.wikidata.org/sparql")
COMMONS = os.environ.get("COMMONS_API", "https://commons.wikimedia.org/w/api.php")
PAUSE = float(os.environ.get("PAUSE_S", "1.0"))      # entre deux requêtes, une seule connexion
LOT_COMMONS = 50                                       # titres par requête (maximum de l'API)
JOUEUR_RUGBY = "Q14089670"                             # « joueur de rugby à XV »
AGE_MIN, AGE_MAX = 16, 45                              # âge plausible pendant une saison jouée
LICENCES_OK = re.compile(r"^(cc0(-1\.0)?|pd([-\w.]*)?|public domain|cc-by-([1-4]\.0|2\.5)([-\w]*)?|"
                         r"cc-by-sa-([1-4]\.0|2\.5)([-\w]*)?)$")

LOT_CLUBS = 150                                        # joueurs par requête de clubs
MOTS_VIDES = {"rugby", "club", "football", "union", "team", "national", "nationale", "equipe", "de", "du",
              "des", "la", "le", "les", "l", "d", "the", "of", "and", "et", "fc", "f", "c", "rfc", "rc", "sc",
              "xv", "stade", "section", "under", "u18", "u19", "u20", "u21", "u23", "a", "b", "ii", "xv",
              "selection", "seleccion", "nazionale", "squad", "men", "s", "mens"}

STATS = Counter()


# ---------------------------------------------------------------- réseau poli
def requete(url, donnees=None, accept="application/json", essais=3):
    """GET (ou POST si donnees) avec User-Agent, gzip, pause, et respect des refus 429/503."""
    import gzip as _gz
    for essai in range(essais):
        time.sleep(PAUSE)
        corps = urllib.parse.urlencode(donnees).encode("utf-8") if donnees else None
        req = urllib.request.Request(url, data=corps, headers={
            "User-Agent": UA, "Accept": accept, "Accept-Encoding": "gzip"})
        if corps:
            req.add_header("Content-Type", "application/x-www-form-urlencoded")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                brut = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    brut = _gz.decompress(brut)
                STATS["requetes_ok"] += 1
                return json.loads(brut.decode("utf-8"))
        except urllib.error.HTTPError as e:
            STATS[f"http_{e.code}"] += 1
            if e.code in (429, 503) and essai < essais - 1:
                attente = min(int(e.headers.get("Retry-After") or 30), 120)
                print(f"refus {e.code}, pause de {attente} s")
                time.sleep(attente)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            STATS["erreurs_reseau"] += 1
            if essai < essais - 1:
                time.sleep(10)
                continue
            raise RuntimeError(f"réseau : {e}") from e
    raise RuntimeError("abandon après plusieurs refus")


def sparql(texte):
    return requete(SPARQL, {"query": texte, "format": "json"},
                   accept="application/sparql-results+json", essais=2)["results"]["bindings"]


def sparql_par_tranches(modele):
    """Une requête ; si elle dépasse la limite du service (60 s), dix tranches selon le dernier
    chiffre de l'identifiant Wikidata. « {filtre} » dans le modèle reçoit le filtre de tranche."""
    try:
        return sparql(modele.replace("{filtre}", ""))
    except Exception as e:  # noqa: BLE001
        print(f"requête trop lourde ({e}) : passage en dix tranches")
        STATS["requetes_decoupees"] += 1
        lignes = []
        for d in "0123456789":
            lignes += sparql(modele.replace("{filtre}", f'FILTER(STRENDS(STR(?p), "{d}"))'))
        return lignes


# ---------------------------------------------------------------- Wikidata
def lire_wikidata():
    """Deux requêtes : (1) joueurs de rugby avec photo ; (2) tous les noms, pour repérer les homonymes."""
    avec_photo = {}
    for b in sparql_par_tranches(f"""
SELECT ?p ?img ?dob ?lab WHERE {{
  ?p wdt:P106 wd:{JOUEUR_RUGBY} ; wdt:P18 ?img .
  {{filtre}}
  OPTIONAL {{ ?p wdt:P569 ?dob . }}
  {{ ?p rdfs:label ?lab . }} UNION {{ ?p skos:altLabel ?lab . }}
  FILTER(LANG(?lab) IN ("en", "fr", "mul", "it", "es"))
}}"""):
        q = b["p"]["value"].rsplit("/", 1)[-1]
        x = avec_photo.setdefault(q, {"img": None, "dob": set(), "noms": set()})
        x["img"] = x["img"] or urllib.parse.unquote(b["img"]["value"].rsplit("/", 1)[-1])
        if "dob" in b:
            x["dob"].add(b["dob"]["value"][:10])
        x["noms"].add(C.norm(b["lab"]["value"]))
    STATS["wd_joueurs_avec_photo"] = len(avec_photo)

    porteurs = defaultdict(set)   # nom normalisé -> joueurs de rugby (avec ou sans photo)
    for b in sparql_par_tranches(f"""
SELECT ?p ?lab WHERE {{
  ?p wdt:P106 wd:{JOUEUR_RUGBY} ; rdfs:label ?lab .
  {{filtre}}
  FILTER(LANG(?lab) IN ("en", "fr", "mul"))
}}"""):
        porteurs[C.norm(b["lab"]["value"])].add(b["p"]["value"].rsplit("/", 1)[-1])
    for q, x in avec_photo.items():
        for n in x["noms"]:
            porteurs[n].add(q)
    STATS["wd_joueurs_total"] = len({q for s in porteurs.values() for q in s})
    return avec_photo, porteurs


# ---------------------------------------------------------------- rapprochement
def annees_jouees(j):
    ans = set()
    for _code, saison, _eq in j.get("equipes", []):
        m = re.match(r"(\d{4})", str(saison or ""))
        if m:
            ans.add(int(m.group(1)))
    return ans


def rapprocher(joueurs, avec_photo, porteurs):
    par_nom = defaultdict(list)
    for q, x in avec_photo.items():
        for n in x["noms"]:
            par_nom[n].append(q)
    resultats, verdicts = {}, {}
    for j in joueurs:
        n = C.norm(j["nom"])
        cands = sorted(set(par_nom.get(n, [])))
        dob = (j.get("naissance") or "")[:10] or None
        if not cands:
            verdicts[n] = "absent_ou_sans_photo"
            continue
        if dob:
            memes = [q for q in cands if dob in avec_photo[q]["dob"]]
            if len(memes) == 1:
                resultats[n] = (memes[0], "sur")
                verdicts[n] = "sur"
                continue
            if len(memes) > 1:
                verdicts[n] = "ambigu"
                continue
            if all(avec_photo[q]["dob"] for q in cands):
                verdicts[n] = "date_differente"
                continue
        # nom seul : un seul joueur de rugby de ce nom dans tout Wikidata, âge plausible
        if len(porteurs.get(n, ())) != 1 or len(cands) != 1:
            verdicts[n] = "ambigu"
            continue
        q = cands[0]
        ans = annees_jouees(j)
        naiss = {int(d[:4]) for d in avec_photo[q]["dob"] if d[:4].isdigit()}
        if naiss and ans and not any(AGE_MIN <= a - y <= AGE_MAX for y in naiss for a in ans):
            verdicts[n] = "age_incoherent"
            continue
        resultats[n] = (q, "nom_club" if naiss else "nom_club_sans_date")
        verdicts[n] = resultats[n][1]
    return resultats, verdicts


# ---------------------------------------------------------------- contrôle par le club (option B)
def jetons(texte):
    return frozenset(m for m in C.norm(texte).split() if m not in MOTS_VIDES)


def lire_clubs(qids):
    """Pour chaque joueur Wikidata : noms de ses clubs et sélections (P54), avec leurs alias et
    la ville du siège (P159) ou le lieu (P131), pour reconnaître « Pau » dans « Section paloise »."""
    clubs, libelles, pays = defaultdict(set), defaultdict(set), defaultdict(set)
    liste = sorted(qids)
    for i in range(0, len(liste), LOT_CLUBS):
        valeurs = " ".join("wd:" + q for q in liste[i:i + LOT_CLUBS])
        for b in sparql(f"""
SELECT ?p ?lab ?k WHERE {{
  VALUES ?p {{ {valeurs} }}
  {{ ?p wdt:P54 ?e . ?e rdfs:label ?lab . BIND("nom" AS ?k) }}
  UNION {{ ?p wdt:P54 ?e . ?e skos:altLabel ?lab . }}
  UNION {{ ?p wdt:P54 ?e . ?e wdt:P159 ?v . ?v rdfs:label ?lab . }}
  UNION {{ ?p wdt:P54 ?e . ?e wdt:P131 ?v . ?v rdfs:label ?lab . }}
  UNION {{ ?p wdt:P1532|wdt:P27 ?v . ?v rdfs:label ?lab . BIND("pays" AS ?k) }}
  FILTER(LANG(?lab) IN ("en", "fr", "mul", "it", "es"))
}}"""):
            q = b["p"]["value"].rsplit("/", 1)[-1]
            if b.get("k", {}).get("value") == "pays":
                j = jetons(b["lab"]["value"])
                if j:
                    pays[q].add(j)
                continue
            j = jetons(b["lab"]["value"])
            if j:
                clubs[q].add(j)
            if b.get("k") and b["lab"].get("xml:lang") in ("fr", "en"):
                libelles[q].add(b["lab"]["value"])
    return clubs, libelles, pays


def mots_proches(x, y):
    """Même mot, ou mot de 5 lettres et plus à orthographe voisine : l'un commence par l'autre,
    même radical sur un mot long, ou faute de frappe (ressemblance d'au moins 85 %).
    Toulouse et Toulon restent différents."""
    if x == y:
        return True
    court, long_ = sorted((x, y), key=len)
    if len(court) < 5:
        return False
    if long_.startswith(court):                       # Toulon / Toulonnais, Harlequin / Harlequins
        return True
    debut = len(os.path.commonprefix([x, y]))
    if len(court) >= 7 and debut >= len(court) - 1:   # Bayonne / Bayonnais, Toulouse / Toulousain
        return True
    return difflib.SequenceMatcher(None, x, y).ratio() >= 0.85   # faute de frappe


def inclus(petit, grand):
    return all(any(mots_proches(m, g) for g in grand) for m in petit)


def deux_mots_communs(a, b):
    """Club renommé ou nom de sponsor changé : au moins deux mots de 4 lettres et plus en commun."""
    return sum(1 for m in a if len(m) >= 4 and any(mots_proches(m, g) for g in b if len(g) >= 4)) >= 2


def club_confirme(noms_appli, jeux_wd):
    """Vrai si un nom d'équipe de l'appli et un nom de club Wikidata se recouvrent entièrement
    (chaque mot de l'un a un mot proche dans l'autre, mots vides retirés)."""
    for nom in noms_appli:
        a = jetons(nom)
        if a and any(inclus(a, w) or inclus(w, a) or deux_mots_communs(a, w) for w in jeux_wd):
            return True
    return False


def selection_confirmee(noms_appli, jeux_pays):
    """Vrai si une équipe de l'appli porte le nom d'un pays dont le joueur a la nationalité
    (sportive ou civile) selon Wikidata : « Romania » et nationalité Roumanie."""
    for nom in noms_appli:
        a = jetons(nom)
        if a and any(a == p or inclus(p, a) for p in jeux_pays):
            return True
    return False


NON_RECONNUS = defaultdict(lambda: {"n": 0, "wd": Counter()})


def controler_clubs(joueurs, resultats, verdicts, noms_equipes):
    a_controler = {n: q for n, (q, niv) in resultats.items() if niv.startswith("nom_club")}
    STATS["confirmes_par_nationalite"] = 0
    if not a_controler:
        return
    clubs, libelles, pays = lire_clubs(set(a_controler.values()))
    par_nom = {C.norm(j["nom"]): j for j in joueurs}
    for n, q in a_controler.items():
        noms = {noms_equipes.get(e[2]) or str(e[2]).removeprefix("r:") for e in par_nom[n].get("equipes", [])}
        if selection_confirmee(noms, pays.get(q, ())):
            resultats[n] = (resultats[n][0], resultats[n][1].replace("nom_club", "nom_selection"))
            STATS["confirmes_par_nationalite"] += 1
            continue
        if not clubs.get(q):
            verdicts[n] = "club_inconnu"
            del resultats[n]
        elif not club_confirme(noms, clubs[q]):
            verdicts[n] = "club_different"
            del resultats[n]
            cle = " / ".join(sorted(noms))
            NON_RECONNUS[cle]["n"] += 1
            NON_RECONNUS[cle]["wd"].update(libelles.get(q, ()))


# ---------------------------------------------------------------- Commons
def texte_simple(h):
    t = html.unescape(re.sub(r"<[^>]+>", " ", h or ""))
    return re.sub(r"\s+", " ", t).strip()[:160]


def lire_licences(fichiers):
    infos = {}
    liste = sorted(fichiers)
    for i in range(0, len(liste), LOT_COMMONS):
        lot = liste[i:i + LOT_COMMONS]
        rep = requete(COMMONS, {
            "action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo",
            "iiprop": "extmetadata|mime", "iiextmetadatafilter":
                "LicenseShortName|License|LicenseUrl|Artist|Credit|AttributionRequired|Restrictions",
            "titles": "|".join("File:" + f for f in lot), "maxlag": "5"})
        norm_titres = {x["to"]: x["from"] for x in rep.get("query", {}).get("normalized", [])}
        for page in rep.get("query", {}).get("pages", []):
            titre = norm_titres.get(page.get("title"), page.get("title", ""))
            nom = titre.split(":", 1)[-1]
            ii = (page.get("imageinfo") or [{}])[0]
            meta = {k: (v or {}).get("value", "") for k, v in (ii.get("extmetadata") or {}).items()}
            infos[nom.replace(" ", "_")] = {
                "licence_code": str(meta.get("License", "")).strip().lower(),
                "licence": texte_simple(meta.get("LicenseShortName")),
                "licence_url": texte_simple(meta.get("LicenseUrl")),
                "auteur": texte_simple(meta.get("Artist")) or texte_simple(meta.get("Credit")),
                "restrictions": texte_simple(meta.get("Restrictions")),
                "mime": ii.get("mime", ""), "absent": "missing" in page}
    return infos


def licence_ok(info):
    if not info or info["absent"]:
        return False, "fichier_introuvable"
    if not info["mime"].startswith("image/") or info["mime"] in ("image/tiff",):
        return False, "format"
    if not LICENCES_OK.match(info["licence_code"]):
        return False, "licence_refusee"
    if info["licence_code"].startswith("cc-by") and not info["auteur"]:
        return False, "auteur_inconnu"
    return True, "ok"


# ---------------------------------------------------------------- couleurs des clubs (1.4.0)
RUGBY_XV = "Q5849"                                   # sport : rugby à XV
EXCLUS_COULEURS = re.compile(r"\b(women|womens|feminin|feminine|femmes|ladies|u18|u19|u20|u21|u23|academy|espoirs|sevens|a team)\b")


def couleurs_clubs(noms_equipes):
    """Couleurs officielles (dans l'ordre déclaré) des équipes de l'appli. Rapprochement par le nom
    (libellés et alias) ou, à défaut, par la ville du siège, et seulement si un seul club correspond."""
    clubs = {}
    for b in sparql(f"""
SELECT ?c ?lab ?k ?hex ?ord WHERE {{
  ?c wdt:P641 wd:{RUGBY_XV} ; p:P6364 ?st .
  ?st ps:P6364 ?col . ?col wdt:P465 ?hex .
  OPTIONAL {{ ?st pq:P1545 ?ord . }}
  {{ ?c rdfs:label ?lab . BIND("nom" AS ?k) }} UNION {{ ?c skos:altLabel ?lab . BIND("nom" AS ?k) }}
  UNION {{ ?c wdt:P159 ?v . ?v rdfs:label ?lab . BIND("ville" AS ?k) }}
  FILTER(LANG(?lab) IN ("en", "fr", "mul", "it", "es"))
}}"""):
        q = b["c"]["value"].rsplit("/", 1)[-1]
        x = clubs.setdefault(q, {"noms": set(), "villes": set(), "coul": {}, "exclu": False})
        lab = b["lab"]["value"]
        if b["k"]["value"] == "nom":
            x["noms"].add(jetons(lab))
            if EXCLUS_COULEURS.search(C.norm(lab)):
                x["exclu"] = True
        else:
            x["villes"].add(jetons(lab))
        hexa = "#" + b["hex"]["value"].strip().lstrip("#").upper()[:6]
        try:
            ordre = int(b.get("ord", {}).get("value", 99))
        except ValueError:
            ordre = 99
        x["coul"][hexa] = min(ordre, x["coul"].get(hexa, 99))
    clubs = {q: x for q, x in clubs.items() if not x["exclu"] and x["coul"]}
    STATS["wd_clubs_colores"] = len(clubs)
    sortie = {}
    for cle, nom in sorted(noms_equipes.items()):
        a = jetons(nom)
        if not a:
            continue
        cands = [q for q, x in clubs.items() if any(a == w for w in x["noms"])]
        if not cands:
            cands = [q for q, x in clubs.items() if any(inclus(a, w) or inclus(w, a) for w in x["noms"] if w)]
        if not cands:
            cands = [q for q, x in clubs.items() if any(a == v for v in x["villes"])]
        if len(set(cands)) != 1:
            STATS["couleurs_ambigues" if cands else "couleurs_introuvables"] += 1
            continue
        coul = [h for h, _o in sorted(clubs[cands[0]]["coul"].items(), key=lambda kv: (kv[1], kv[0]))]
        sortie[cle] = {"couleurs": coul[:3], "wikidata": cands[0]}
    STATS["equipes_colorees"] = len(sortie)
    return sortie


# ---------------------------------------------------------------- principal
def main():
    debut = time.time()
    garde = os.path.join(C.ETAT, "photos-derniere.txt")
    derniere = (C.lire_texte(garde) or "").strip()
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and derniere:
        try:
            ecart = (datetime.now(timezone.utc).date() - datetime.fromisoformat(derniere).date()).days
        except ValueError:
            ecart = INTERVALLE_JOURS
        if ecart < INTERVALLE_JOURS:
            print(f"Photos cherchées il y a {ecart} jour(s) : prochaine recherche dans "
                  f"{INTERVALLE_JOURS - ecart} jour(s).")
            return 0
    if not C.CODE:
        print("CODE_TML absent : arrêt, rien n'est écrit.")
        return 1
    index = C.lire_chiffre(os.path.join(C.DONNEES, "joueurs-index.json"), None)
    if not index:
        print("donnees/joueurs-index.json absent : lancer d'abord la collecte (collecteur 1.2.0 ou plus).")
        return 1
    joueurs = index["joueurs"]
    avec_photo, porteurs = lire_wikidata()
    resultats, verdicts = rapprocher(joueurs, avec_photo, porteurs)
    noms_equipes = (C.lire_chiffre(os.path.join(C.DONNEES, "equipes.json"), {}) or {}).get("equipes", {})
    controler_clubs(joueurs, resultats, verdicts, noms_equipes)

    fichiers = {avec_photo[q]["img"].replace(" ", "_") for q, _niv in resultats.values()}
    infos = lire_licences(fichiers) if fichiers else {}
    photos, refus = {}, Counter()
    for n, (q, niveau) in sorted(resultats.items()):
        f = avec_photo[q]["img"].replace(" ", "_")
        ok, motif = licence_ok(infos.get(f))
        if not ok:
            verdicts[n] = motif
            refus[motif] += 1
            continue
        i = infos[f]
        photos[n] = {
            "wikidata": q, "niveau": niveau,
            "image": "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(f) + "?width=240",
            "page": "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(f),
            "auteur": i["auteur"] or None, "licence": i["licence"] or i["licence_code"],
            "licence_url": i["licence_url"] or None,
            "droit_a_l_image": bool(re.search(r"personality", i["restrictions"], re.I))}

    sel = C.sel_commun()
    C.ecrire_json(os.path.join(C.DONNEES, "photos.json"), C.chiffrer({
        "v": 1, "source": "Wikidata (CC0) et Wikimedia Commons (licence propre à chaque photo)",
        "note": "Crédit à afficher avec chaque photo : auteur, licence, lien vers la page Commons. "
                "Une photo ajoutée à la main remplace toujours la photo automatique.",
        "niveaux": {"sur": "même nom et même date de naissance",
                    "nom_club": "seul joueur de rugby de ce nom dans Wikidata, âge cohérent, club confirmé",
                    "nom_club_sans_date": "seul joueur de rugby de ce nom, club confirmé, date de naissance inconnue",
                    "nom_selection": "seul joueur de rugby de ce nom, âge cohérent, sélection confirmée par sa nationalité",
                    "nom_selection_sans_date": "seul joueur de rugby de ce nom, sélection confirmée, date inconnue"},
        "maj": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "joueurs": photos}, C.CODE, sel))

    # couleurs officielles des clubs (indépendant des photos : une erreur ici n'annule rien)
    try:
        couleurs = couleurs_clubs(noms_equipes)
        C.ecrire_json(os.path.join(C.DONNEES, "couleurs.json"), C.chiffrer({
            "v": 1, "source": "Wikidata (CC0) : couleur officielle P6364, code couleur P465",
            "maj": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "equipes": couleurs}, C.CODE, sel))
    except Exception as e:  # noqa: BLE001
        print(f"couleurs des clubs : échec ({e})")
        STATS["couleurs_echec"] += 1

    # rapport : chiffres seulement
    par_comp = defaultdict(Counter)
    for j in joueurs:
        n = C.norm(j["nom"])
        v = "photo" if n in photos else verdicts.get(n, "absent_ou_sans_photo")
        for code in sorted({e[0] for e in j.get("equipes", [])}):
            par_comp[code]["joueurs"] += 1
            par_comp[code]["avec_naissance"] += bool(j.get("naissance"))
            par_comp[code][v] += 1
    tot = Counter(("photo" if C.norm(j["nom"]) in photos else verdicts.get(C.norm(j["nom"]), "absent_ou_sans_photo"))
                  for j in joueurs)
    niv = Counter(p["niveau"] for p in photos.values())
    lic = Counter(p["licence"] for p in photos.values())
    L = [f"# Photos de joueurs ({VERSION})", "",
         f"Passage du {datetime.now(timezone.utc):%d/%m/%Y à %H:%M} UTC, durée {time.time() - debut:.0f} s.", "",
         "Aucun nom de joueur dans ce rapport. Détail chiffré dans `donnees/photos.json`. "
         f"Recherche une fois tous les {INTERVALLE_JOURS} jours.", "",
         "## Résultat global", "",
         f"- Joueurs de l'appli : {len(joueurs)} (dont {sum(1 for j in joueurs if j.get('naissance'))} avec date de naissance)",
         f"- Wikidata : {STATS['wd_joueurs_total']} joueurs de rugby, dont {STATS['wd_joueurs_avec_photo']} avec photo",
         f"- **Photos retenues : {len(photos)}** ({100 * len(photos) / max(len(joueurs), 1):.1f} %)",
         f"  - sûres (nom + date de naissance) : {niv['sur']}",
         f"  - nom + club confirmé, âge cohérent : {niv['nom_club']}",
         f"  - nom + club confirmé, date inconnue : {niv['nom_club_sans_date']}",
         f"  - nom + sélection confirmée par la nationalité : "
         f"{niv['nom_selection'] + niv['nom_selection_sans_date']}", "",
         "## Écartés", "",
         "| Motif | Joueurs |", "|---|---|"]
    libelles = {"absent_ou_sans_photo": "pas trouvé dans Wikidata, ou sans photo",
                "ambigu": "homonymes (plusieurs joueurs de ce nom)", "date_differente": "date de naissance différente",
                "age_incoherent": "âge incohérent avec les saisons",
                "club_inconnu": "nom seul, aucun club dans Wikidata",
                "club_different": "nom seul, aucun club commun", "licence_refusee": "licence non retenue",
                "auteur_inconnu": "auteur inconnu (crédit impossible)", "format": "format d'image",
                "fichier_introuvable": "fichier introuvable sur Commons"}
    for k, lib in libelles.items():
        L.append(f"| {lib} | {tot[k]} |")
    L += ["", "## Par compétition", "",
          "| Compétition | Joueurs | Avec naissance | Photos | % |", "|---|---|---|---|---|"]
    for code in sorted(par_comp):
        c = par_comp[code]
        L.append(f"| {code} | {c['joueurs']} | {c['avec_naissance']} | {c['photo']} | "
                 f"{100 * c['photo'] / max(c['joueurs'], 1):.0f} % |")
    L += ["", "## Licences des photos retenues", "", "| Licence | Photos |", "|---|---|"]
    for k, v in lic.most_common():
        L.append(f"| {k} | {v} |")
    L += ["", f"Photos signalées « droit à l'image » sur Commons : "
              f"{sum(p['droit_a_l_image'] for p in photos.values())}", "",
          "## Clubs non reconnus (nom seul, aucun club commun)", "",
          "Équipe(s) du joueur dans l'appli, puis les clubs que Wikidata lui donne. "
          "Sert à repérer les écritures différentes d'un même club.", "",
          "| Équipe(s) dans l'appli | Joueurs | Clubs selon Wikidata (les plus fréquents) |", "|---|---|---|"]
    for cle, x in sorted(NON_RECONNUS.items(), key=lambda kv: (-kv[1]["n"], kv[0]))[:60]:
        wd = ", ".join(f"{k} ({v})" for k, v in x["wd"].most_common(6)).replace("|", "/")
        L.append(f"| {cle.replace('|', '/')} | {x['n']} | {wd} |")
    L += ["", "## Couleurs des clubs (écussons)", "",
          f"- Clubs de rugby à XV colorés dans Wikidata : {STATS['wd_clubs_colores']}",
          f"- Équipes de l'appli colorées : {STATS['equipes_colorees']} sur {len(noms_equipes)}",
          f"- Ambiguës (plusieurs clubs possibles) : {STATS['couleurs_ambigues']} · introuvables : {STATS['couleurs_introuvables']}"
          + (" · **échec de la lecture**" if STATS["couleurs_echec"] else "")]
    L += ["", "## Requêtes", "", f"- Réussies : {STATS['requetes_ok']}"]
    for k, v in sorted(STATS.items()):
        if k.startswith("http_") or k == "erreurs_reseau":
            L.append(f"- {k} : {v}")
    C.ecrire_texte(os.path.join(C.RAPPORT, "photos.md"), "\n".join(L) + "\n")
    C.ecrire_texte(garde, datetime.now(timezone.utc).date().isoformat() + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
