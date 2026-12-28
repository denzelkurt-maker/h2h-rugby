#!/usr/bin/env python3
"""Collecteur H2H Rugby à XV.

Version 1.1.0 du 22/12/2026. Rédigé avec Claude.
1.1.0 : feuilles de match de la saison en cours (Highlightly /matches/{id}) en priorité sur le rattrapage ;
        listes des joueurs par équipe et par saison (Highlightly, sinon rugby-data) ; matchs « attribués »
        (état F) ; un match rugby-data absent de Highlightly est gardé, sauf doublon probable.
1.0.2 : corrections officielles vérifiées (etat/corrections-scores.json) pour départager les sources.
1.0.1 : score en désaccord entre les sources -> match « D » (incertain, exclu des statistiques) ;
        match passé sans score chez Highlightly -> score de rugby-data ; rapport des matchs non retrouvés.

Sources :
  - Highlightly Rugby API (offre gratuite, 100 requêtes par jour) : saison en cours, programme,
    classements officiels publiés, historique depuis 2020. Conditions du 03/11/2026 : stockage et
    usage dans sa propre application autorisés ; pas de redistribution en fichier ou en jeu de données.
    Ces données ne sont JAMAIS écrites en clair : AES-256-GCM, clé dérivée du secret CODE_TML
    (même format que l'appli tennis, « h2h-tml-1 »).
  - rugby-data (github.com/transientlunatic/rugby-data, licence MIT du projet) : historique depuis 1871,
    nombre d'essais quand les actions de jeu concordent avec le score. Relu seulement si le dépôt a changé.

Règles : aucun score estimé ; aucun classement calculé (les classements sont ceux publiés par la source) ;
un score qui diffère entre les deux sources est signalé, jamais tranché.

Secrets lus dans l'environnement : HIGHLIGHTLY_KEY, CODE_TML. Ni l'un ni l'autre n'est jamais écrit.
"""
import base64
import gzip
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

VERSION = "1.2.1 du 28/12/2026"
RACINE = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.join(RACINE, "donnees")
ETAT = os.path.join(RACINE, "etat")
RAPPORT = os.path.join(RACINE, "rapport")

HL_BASE = os.environ.get("HL_BASE", "https://rugby.highlightly.net")
HL_CLE = os.environ.get("HIGHLIGHTLY_KEY", "").strip()
CODE = os.environ.get("CODE_TML", "").strip()
UA = "h2h-rugby-collecteur/" + VERSION.split()[0] + " (+https://github.com/denzelkurt-maker/h2h-rugby)"

PLAFOND_NUIT = 80          # requêtes Highlightly au plus par passage
RESERVE = 15               # on n'entame jamais les 15 dernières requêtes du jour
PREMIERE_SAISON_HL = 2020
JOURS_AVANT, JOURS_APRES = 2, 7   # résultats de J-2 à J, programme jusqu'à J+7
ITERATIONS = 600_000       # identique au tennis (PBKDF2-SHA256)

RD_DEPOT = "https://github.com/transientlunatic/rugby-data"

# code, nom affiché, zone, ids Highlightly, préfixes rugby-data, type de saison
#   "saison" : saison à cheval sur deux années (2026 = 2026-27) ; "annee" : année civile
COMPETITIONS = [
    ("top14", "Top 14", "France", [14400], ["top14"], "saison"),
    ("prod2", "Pro D2", "France", [15251], ["pro-d2"], "saison"),
    ("prem", "Premiership", "Angleterre", [11847], ["premiership"], "saison"),
    ("urc", "URC (ex-Celtic League, Pro12, Pro14)", "Celtes", [65460], ["celtic"], "saison"),
    ("ccup", "Champions Cup", "Europe", [46738], ["euro-champions"], "saison"),
    ("chal", "Challenge Cup", "Europe", [45036], ["euro-challenge"], "saison"),
    ("6n", "Six Nations (ex-Home Nations, Five Nations)", "Europe", [44185],
     ["six-nations", "five-nations", "home-nations"], "annee"),
    ("trc", "Rugby Championship (ex-Tri-Nations)", "Hémisphère Sud", [73119],
     ["rugby-championship", "tri-nations"], "annee"),
    ("nc", "Nations Championship", "Monde", [124179], [], "annee"),
    ("sr", "Super Rugby", "Hémisphère Sud", [61205], ["super-rugby"], "annee"),
    ("cdm", "Coupe du monde", "Monde", [59503], ["rugby-world-cup"], "annee"),
    ("tests", "Tests internationaux", "Monde", [72268, 79927],
     ["mid-year-internationals", "end-of-year-internationals", "historical-internationals"], "annee"),
    ("pnc", "Pacific Nations Cup", "Pacifique", [77374], [], "annee"),
    ("jpn", "Japan League One (ex-Top League)", "Japon", [23761], ["japan-league-one"], "saison"),
    ("sra", "Super Rugby Américas (ex-Súper Liga Americana)", "Amériques", [35675], [], "annee"),
]
PAR_CODE = {c[0]: c for c in COMPETITIONS}
PAR_HL = {hid: c[0] for c in COMPETITIONS for hid in c[3]}
PAR_RD = {p: c[0] for c in COMPETITIONS for p in c[4]}
# feuilles de match lues chez Highlightly (saison en cours), dans cet ordre de priorité
FEUILLES_COMPETITIONS = ["top14", "prod2", "prem", "urc", "ccup", "chal", "6n", "nc", "trc", "sr"]
INCONNUES = {"tbc", "tbd", "to be confirmed", "to be determined", "unknown", "a determiner"}

README = """# H2H Rugby

Application personnelle et non commerciale de statistiques de rugby à XV masculin : face-à-face entre équipes, résultats, classements officiels.

## Fonctionnement

- `collecteur.py` construit chaque nuit les fichiers de `donnees/` (planification : `.github/workflows/collecte.yml`) : matchs, équipes, classements officiels, joueurs, fiches de match et records.
- `actualites.py` lit une fois par jour les flux RSS d'éditeurs dont les conditions ont été lues ; seuls le titre, la date, l'image du flux, le lien et la source sont gardés, jamais le texte des articles.
- `rapport/rapport.md` et `rapport/actualites.md` décrivent la dernière collecte.
- `etat/` garde la mémoire du collecteur entre deux passages.

## Sources et licences

| Source | Usage | Licence |
|---|---|---|
| [Highlightly Rugby API](https://highlightly.net) | Résultats, programme, classements officiels et feuilles de match depuis 2020. **Fichiers chiffrés** (`donnees/*.json` sauf `index.json`, `etat/hl-*.json`) : usage dans sa propre application, sans redistribution | Conditions Highlightly |
| [rugby-data](https://github.com/transientlunatic/rugby-data) (Daniel Williams et contributeurs) | Historique des matchs depuis 1871, nombre d'essais, compositions des saisons passées | Licence MIT du projet |
| Le Figaro, BBC Sport, RTÉ, SA Rugby Magazine, Olé | Titres d'actualités (flux RSS), **fichier chiffré**, usage personnel, lien vers l'article et crédit de la source | Conditions de chaque éditeur |

Aucun classement n'est calculé : seuls les classements publiés sont repris. Les records affichés sont calculés dans les données disponibles, sur la période indiquée : ce ne sont pas des records officiels. Aucun lien avec les ligues, fédérations ou clubs cités, dont les noms sont utilisés à titre descriptif.
"""


# ---------------------------------------------------------------- journal
class Journal:
    def __init__(self):
        self.lignes, self.alertes, self.chiffres = [], [], {}
        self.t0 = time.time()

    def info(self, texte):
        ligne = f"{time.time() - self.t0:6.1f}s  {texte}"
        self.lignes.append(ligne)
        print(ligne, flush=True)

    def alerte(self, texte):
        self.alertes.append(texte)
        self.info("ALERTE " + texte)


J = Journal()


# ---------------------------------------------------------------- fichiers
def lire_json(chemin, defaut=None):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defaut


def ecrire_json(chemin, objet, compact=True):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        if compact:
            json.dump(objet, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(objet, f, ensure_ascii=False, indent=1)
    os.replace(tmp, chemin)


def lire_texte(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def ecrire_texte(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(texte)


# ---------------------------------------------------------------- chiffrement (format du tennis)
_CLES = {}


def cle_derivee(code, sel):
    if (code, sel) not in _CLES:
        _CLES[(code, sel)] = hashlib.pbkdf2_hmac("sha256", code.encode("utf-8"), sel, ITERATIONS, 32)
    return _CLES[(code, sel)]


def chiffrer(objet, code, sel):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    iv = secrets.token_bytes(12)
    clair = gzip.compress(json.dumps(objet, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), mtime=0)
    b64 = lambda x: base64.b64encode(x).decode("ascii")  # noqa: E731
    return {"format": "h2h-tml-1", "algo": "AES-256-GCM", "kdf": "PBKDF2-SHA256",
            "iterations": ITERATIONS, "sel": b64(sel), "iv": b64(iv), "contenu": "json+gzip",
            "donnees": b64(AESGCM(cle_derivee(code, sel)).encrypt(iv, clair, None))}


def dechiffrer(env, code):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    sel = base64.b64decode(env["sel"])
    clair = AESGCM(cle_derivee(code, sel)).decrypt(base64.b64decode(env["iv"]), base64.b64decode(env["donnees"]), None)
    return json.loads(gzip.decompress(clair).decode("utf-8"))


def sel_commun():
    chemin = os.path.join(ETAT, "sel.txt")
    h = (lire_texte(chemin) or "").strip()
    if len(h) != 32:
        h = secrets.token_hex(16)
        ecrire_texte(chemin, h + "\n")
    return bytes.fromhex(h)


def lire_chiffre(chemin, defaut):
    """Absent -> défaut. Illisible (mauvais code) -> exception : on n'écrase jamais ce qu'on n'a pas relu."""
    env = lire_json(chemin)
    if not env:
        return defaut
    return dechiffrer(env, CODE)


def empreinte_contenu(objet):
    return hashlib.sha256(json.dumps(objet, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()[:16]


def ecrire_chiffre_si_change(chemin, objet, sel, empreintes):
    """Ne réécrit (et ne fait changer) le fichier chiffré que si son contenu a changé."""
    e = empreinte_contenu(objet)
    nom = os.path.relpath(chemin, RACINE)
    if empreintes.get(nom) == e and os.path.exists(chemin):
        return e, False
    ecrire_json(chemin, chiffrer(objet, CODE, sel))
    empreintes[nom] = e
    return e, True


# ---------------------------------------------------------------- outils
def norm(nom):
    s = unicodedata.normalize("NFKD", str(nom or "")).encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


def libelle_saison(code, annee):
    if PAR_CODE[code][5] == "saison":
        return f"{annee}-{str(annee + 1)[2:]}"
    return str(annee)


def annee_saison(code, jour):
    """Saison d'un match daté (rugby-data) : convention de la compétition, pas un calcul de résultat."""
    y, m = int(jour[:4]), int(jour[5:7])
    if PAR_CODE[code][5] == "saison":
        return y if m >= 7 else y - 1
    return y


def etat_hl(description):
    d = norm(description)
    if "award" in d:
        return "F"          # match attribué sur tapis vert
    if d in ("finished", "after extra time", "after penalties", "aet", "ft", "ended") or d.startswith("finished"):
        return "T"
    if "not started" in d or d in ("scheduled", "tbd", "time to be defined"):
        return "A"
    if any(k in d for k in ("postpon", "cancel", "abandon", "suspend", "delay", "interrupt")):
        return "R"
    if any(k in d for k in ("progress", "half", "live", "break", "1st", "2nd", "first", "second")):
        return "E"
    return "X"


def score_hl(texte):
    m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", str(texte or ""))
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


# ---------------------------------------------------------------- Highlightly
class Highlightly:
    def __init__(self):
        self.appels = 0
        self.restant = None
        self.limite = None
        self.erreurs = 0
        self.arret = None

    def possible(self, n=1):
        if self.arret:
            return False
        if self.appels + n > PLAFOND_NUIT:
            self.arret = f"plafond de {PLAFOND_NUIT} requêtes par passage atteint"
            return False
        if self.restant is not None and self.restant - n < RESERVE:
            self.arret = f"réserve atteinte (quota restant {self.restant})"
            return False
        return True

    def get(self, chemin, params=None):
        if not self.possible():
            return None
        url = HL_BASE + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
        req = urllib.request.Request(url, headers={"x-rapidapi-key": HL_CLE, "User-Agent": UA,
                                                   "Accept": "application/json"})
        self.appels += 1
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                statut, ent, corps = r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            statut, ent, corps = e.code, e.headers, e.read()
        except Exception as e:  # réseau
            self.erreurs += 1
            J.alerte(f"Highlightly {chemin} {params or ''} : {type(e).__name__}")
            return None
        rest = ent.get("x-ratelimit-requests-remaining") if ent else None
        lim = ent.get("x-ratelimit-requests-limit") if ent else None
        if rest is not None and str(rest).isdigit():
            self.restant = int(rest)
        if lim is not None and str(lim).isdigit():
            self.limite = int(lim)
        if statut == 429:
            self.arret = "quota du jour épuisé (HTTP 429)"
            J.alerte("Highlightly : HTTP 429, arrêt des appels")
            return None
        if statut != 200:
            self.erreurs += 1
            J.alerte(f"Highlightly {chemin} {params or ''} : HTTP {statut} {corps[:150]!r}")
            if statut in (401, 403):
                self.arret = f"clé refusée (HTTP {statut})"
            return None
        try:
            return json.loads(corps)
        except ValueError:
            self.erreurs += 1
            J.alerte(f"Highlightly {chemin} : réponse non JSON")
            return None

    def pages(self, chemin, params, max_pages=6):
        """Toutes les pages (limit 100). Renvoie (liste, complet)."""
        tout, offset = [], 0
        for _ in range(max_pages):
            p = dict(params, limit=100, offset=offset)
            rep = self.get(chemin, p)
            if rep is None:
                return tout, False
            lot = rep.get("data") if isinstance(rep, dict) else rep
            lot = lot or []
            tout += lot
            total = (rep.get("pagination") or {}).get("totalCount") if isinstance(rep, dict) else None
            if not lot or total is None or len(tout) >= int(total):
                return tout, True
            offset += 100
        return tout, False


def ranger_match_hl(store, m, stats):
    """store = {"matchs": {code: {id: [...]}}, "equipes": {id: nom}}"""
    lg = m.get("league") or {}
    code = PAR_HL.get(lg.get("id"))
    if not code:
        return None
    h, a = m.get("homeTeam") or {}, m.get("awayTeam") or {}
    if h.get("id") is None or a.get("id") is None or h.get("id") == a.get("id") \
            or norm(h.get("name")) in INCONNUES or norm(a.get("name")) in INCONNUES:
        stats["hl_affiche_a_determiner"] += 1
        return None
    store["equipes"][str(h["id"])] = h.get("name") or store["equipes"].get(str(h["id"]))
    store["equipes"][str(a["id"])] = a.get("name") or store["equipes"].get(str(a["id"]))
    st = m.get("state") or {}
    etat = etat_hl(st.get("description"))
    sd, se = score_hl(st.get("score"))
    if etat not in ("T", "F"):
        sd = se = None
    elif etat == "T" and sd is None:
        etat = "X"
        stats["hl_termine_sans_score_lisible"] += 1
    if etat == "X":
        stats["hl_etat_inconnu:" + str(st.get("description"))] += 1
    saison = lg.get("season")
    store["matchs"].setdefault(code, {})[str(m.get("id"))] = [
        str(m.get("date") or "")[:16], saison, m.get("week"), h["id"], a["id"], sd, se, etat]
    return code


def collecter_highlightly(hl, store, etat_bf, stats):
    aujourdhui = datetime.now(timezone.utc).date()
    # 1. Saisons disponibles par ligue (une fois par mois)
    saisons = etat_bf.setdefault("saisons", {})
    for code, _, _, ids, _, _ in COMPETITIONS:
        for hid in ids:
            info = saisons.get(str(hid))
            if info and info.get("lu", "") >= (aujourdhui - timedelta(days=30)).isoformat():
                continue
            rep = hl.get(f"/leagues/{hid}")
            if rep is None:
                continue
            lot = rep.get("data") if isinstance(rep, dict) and "data" in rep else rep
            obj = lot[0] if isinstance(lot, list) and lot else (lot if isinstance(lot, dict) else {})
            vals = sorted({int(s.get("season")) for s in (obj.get("seasons") or [])
                           if isinstance(s, dict) and str(s.get("season", "")).isdigit()})
            saisons[str(hid)] = {"lu": aujourdhui.isoformat(), "saisons": vals}
            J.info(f"Saisons Highlightly {code} ({hid}) : {vals}")

    # 2. Résultats récents et programme, par date
    for k in range(-JOURS_AVANT, JOURS_APRES + 1):
        jour = (aujourdhui + timedelta(days=k)).isoformat()
        lot, complet = hl.pages("/matches", {"date": jour})
        for m in lot:
            if ranger_match_hl(store, m, stats):
                stats["hl_matchs_par_date"] += 1
        if not complet:
            stats["hl_dates_incompletes"] += 1

    # 3. Classements des compétitions en cours (match dans les 14 derniers ou 14 prochains jours)
    lim_bas = (aujourdhui - timedelta(days=14)).isoformat()
    lim_haut = (aujourdhui + timedelta(days=14)).isoformat()
    for code, _, _, ids, _, _ in COMPETITIONS:
        actifs = [v for v in store["matchs"].get(code, {}).values() if lim_bas <= v[0][:10] <= lim_haut]
        if not actifs:
            continue
        saison = max(v[1] for v in actifs if v[1] is not None) if any(v[1] is not None for v in actifs) else None
        if saison is None:
            continue
        lire_classement(hl, store, code, ids, saison, aujourdhui, stats)

    # 3 bis. Feuilles de match de la saison en cours (priorité [toi, 22/12/2026]), du plus récent au plus ancien
    lire_feuilles(hl, store, aujourdhui, stats)

    # 4. Rattrapage de l'historique, du plus récent au plus ancien
    faits = etat_bf.setdefault("faits", {})
    for code, _, _, ids, _, _ in COMPETITIONS:
        for hid in ids:
            vals = (saisons.get(str(hid)) or {}).get("saisons") or []
            for s in sorted([v for v in vals if v >= PREMIERE_SAISON_HL], reverse=True):
                cle = f"{hid}:{s}"
                f = faits.get(cle)
                # saison close : jamais redemandée ; saison en cours : relue en entier une fois par mois
                if f and (f.get("close") or f.get("le", "") >= (aujourdhui - timedelta(days=30)).isoformat()):
                    continue
                if not hl.possible(2):
                    return
                lot, complet = hl.pages("/matches", {"leagueId": hid, "season": s})
                n = sum(1 for m in lot if ranger_match_hl(store, m, stats))
                if not complet:
                    J.info(f"Rattrapage {code} {s} : interrompu ({n} matchs gardés), repris au prochain passage")
                    return
                # une saison est close quand son dernier match date de plus de 30 jours
                dates = [str(m.get("date") or "")[:10] for m in lot if m.get("date")]
                close = bool(dates) and max(dates) < (aujourdhui - timedelta(days=30)).isoformat()
                if close:
                    lire_classement(hl, store, code, [hid], s, aujourdhui, stats, final=True)
                faits[cle] = {"le": aujourdhui.isoformat(), "matchs": n, "close": close}
                stats["hl_saisons_rattrapees"] += 1
                J.info(f"Rattrapage {code} {s} : {n} matchs{' (saison close)' if close else ''}")


def joueurs_feuille(cote):
    """[numéro, nom, poste, naissance, taille, pays, titulaire]"""
    res = []
    for liste, titulaire in (("initialLineup", 1), ("substitutions", 0)):
        for p in (cote or {}).get(liste) or []:
            if not isinstance(p, dict) or not p.get("name"):
                continue
            res.append([p.get("shirtNumber"), p.get("name"), p.get("position"), str(p.get("birth") or "")[:10] or None,
                        p.get("height"), p.get("countryName"), titulaire])
    return res


def lire_feuilles(hl, store, aujourdhui, stats):
    feuilles = store.setdefault("feuilles", {})
    cands = []
    for code in FEUILLES_COMPETITIONS:
        ms = store["matchs"].get(code, {})
        saisons = [v[1] for v in ms.values() if v[1] is not None]
        if not saisons:
            continue
        en_cours = max(saisons)
        for mid, v in ms.items():
            if v[1] == en_cours and v[7] == "T" and mid not in feuilles:
                cands.append((v[0], code, mid))
    stats["feuilles_a_lire_avant"] = len(cands)
    limite_vide = (aujourdhui - timedelta(days=3)).isoformat()
    for jour, code, mid in sorted(cands, reverse=True):
        if not hl.possible(1):
            break
        rep = hl.get(f"/matches/{mid}")
        if rep is None:
            if hl.arret:
                break
            continue
        obj = rep[0] if isinstance(rep, list) and rep else (rep if isinstance(rep, dict) else {})
        lu = obj.get("lineups") or {}
        d, e = joueurs_feuille(lu.get("home")), joueurs_feuille(lu.get("away"))
        if not d and not e:
            stats["feuilles_vides"] += 1
            if jour[:10] < limite_vide:          # au-delà de 3 jours, on ne redemande plus
                feuilles[mid] = {"vide": True, "lu": aujourdhui.isoformat()}
            continue
        feuilles[mid] = {"d": d, "e": e, "arbitre": (obj.get("referee") or {}).get("name"),
                         "stade": (obj.get("venue") or {}).get("name")}
        stats["feuilles_lues"] += 1
    stats["feuilles_a_lire_apres"] = sum(1 for _, _, m in cands if m not in feuilles)


def lire_classement(hl, store, code, ids, saison, aujourdhui, stats, final=False):
    for hid in ids:
        rep = hl.get("/standings", {"leagueId": hid, "season": saison})
        if not rep:
            continue
        groupes = []
        for g in rep.get("groups") or []:
            lignes = []
            for r in g.get("standings") or []:
                t = r.get("team") or {}
                if t.get("id") is None:
                    continue
                store["equipes"][str(t["id"])] = t.get("name") or store["equipes"].get(str(t["id"]))
                lignes.append([r.get("position"), t["id"], r.get("gamesPlayed"), r.get("wins"), r.get("draws"),
                               r.get("loses"), r.get("scoredPoints"), r.get("receivedPoints"), r.get("points")])
            if lignes:
                groupes.append({"nom": g.get("name"), "lignes": lignes})
        if groupes:
            store["classements"].setdefault(code, {})[str(saison)] = {
                "lu": aujourdhui.isoformat(), "final": final, "groupes": groupes, "source": "Highlightly"}
            stats["hl_classements_lus"] += 1


# ---------------------------------------------------------------- rugby-data
def rd_tete():
    try:
        out = subprocess.run(["git", "ls-remote", RD_DEPOT, "HEAD"], capture_output=True, text=True, timeout=60)
        return out.stdout.split()[0] if out.returncode == 0 and out.stdout else None
    except Exception:
        return None


TYPES_MARQUE = {"try": "E", "penalty try": "EP", "conversion": "T", "penalty": "P", "penalty goal": "P",
                "drop goal": "D", "drop": "D", "dropped goal": "D"}


def ident_rd(code, jour, dom, ext):
    return "r" + hashlib.sha1(f"{code}|{jour[:10]}|{dom}|{ext}".encode("utf-8")).hexdigest()[:10]


def reparer_texte(t):
    """Corrige un nom mal encodé dans la source (« CÃ©dric » -> « Cédric »)."""
    if t and ("Ã" in t or "Â" in t):
        try:
            return t.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return t
    return t


def compo_rd(lu):
    """[numéro, nom, entrées, sorties, jaunes, rouges] (minutes), par numéro croissant."""
    res = []
    for num, pj in (lu or {}).items():
        if not isinstance(pj, dict) or not pj.get("name"):
            continue
        n = int(num) if str(num).isdigit() else num
        res.append([n, reparer_texte(pj["name"]), pj.get("on") or [], pj.get("off") or [], pj.get("yellows") or [],
                    pj.get("reds") or []])
    res.sort(key=lambda x: (not isinstance(x[0], int), x[0] if isinstance(x[0], int) else 0))
    return res


def marques_rd(sc):
    """[minute, type, joueur, valeur] ; type : E essai, EP essai de pénalité, T transformation, P pénalité, D drop."""
    res = []
    for e in sc or []:
        if not isinstance(e, dict):
            continue
        t = str(e.get("type") or "").strip()
        res.append([e.get("minute"), TYPES_MARQUE.get(t.lower(), t), reparer_texte(e.get("player")) or None, e.get("value")])
    return res


def rd_lire(dossier_json):
    """Compacte rugby-data : [code, date, domicile, extérieur, score_d, score_e, essais_d, essais_e, prefixe].
    Joueurs : {"code|saison|équipe": {"feuilles": n, "j": {nom: [feuilles, titulaire, jaunes, rouges]}}}.
    Fiches : {identifiant: {"s": stade, "a": affluence, "j": journée, "d"/"e": compositions, "md"/"me": marqueurs}}."""
    res, stats = [], Counter()
    joueurs, fiches = {}, {}
    for f in sorted(os.listdir(dossier_json)):
        if not f.endswith(".json"):
            continue
        prefixe = re.sub(r"-\d{4}(-\d{4})?\.json$", "", f)
        code = PAR_RD.get(prefixe)
        if not code:
            stats["fichiers_hors_perimetre"] += 1
            continue
        try:
            with open(os.path.join(dossier_json, f), encoding="utf-8") as fh:
                ms = json.load(fh)
        except (OSError, ValueError):
            stats["fichiers_illisibles"] += 1
            continue
        for m in ms if isinstance(ms, list) else []:
            if not isinstance(m, dict):
                continue
            h, a = m.get("home") or {}, m.get("away") or {}
            jour = str(m.get("date") or "")[:16]
            if len(jour) < 10 or not h.get("team") or not a.get("team"):
                stats["matchs_incomplets"] += 1
                continue
            if norm(h["team"]) in INCONNUES or norm(a["team"]) in INCONNUES or norm(h["team"]) == norm(a["team"]):
                stats["affiches_a_determiner"] += 1      # phases finales « TBC v TBC »
                continue
            sd, se = h.get("score"), a.get("score")
            if not isinstance(sd, int) or not isinstance(se, int):
                sd = se = None
            ed = ee = None
            hs, as_ = h.get("scores") or [], a.get("scores") or []
            if sd is not None and hs and as_ and sum(e.get("value") or 0 for e in hs) == sd \
                    and sum(e.get("value") or 0 for e in as_) == se:
                essai = lambda e: str(e.get("type", "")).lower() in ("try", "penalty try")  # noqa: E731
                ed, ee = sum(1 for e in hs if essai(e)), sum(1 for e in as_ if essai(e))
                stats["essais_certains"] += 1
            res.append([code, jour, h["team"], a["team"], sd, se, ed, ee, prefixe])
            stats["matchs"] += 1
            fiche = {"s": m.get("stadium") or None, "a": m.get("attendance") if isinstance(m.get("attendance"), int) else None,
                     "j": m.get("round"), "d": compo_rd(h.get("lineup")), "e": compo_rd(a.get("lineup")),
                     "md": marques_rd(hs), "me": marques_rd(as_)}
            fiche = {k: v for k, v in fiche.items() if v not in (None, [], "")}
            if any(k in fiche for k in ("d", "e", "md", "me")):
                fiches[ident_rd(code, jour, h["team"], a["team"])] = fiche
                stats["fiches_rugby_data"] += 1
            saison = libelle_saison(code, annee_saison(code, jour))
            for cote in (h, a):
                lu = cote.get("lineup")
                if not isinstance(lu, dict) or not lu:
                    continue
                g = joueurs.setdefault(f"{code}|{saison}|{cote['team']}", {"feuilles": 0, "j": {}})
                g["feuilles"] += 1
                stats["feuilles_rugby_data"] += 1
                for num, pj in lu.items():
                    if not isinstance(pj, dict) or not pj.get("name"):
                        continue
                    x = g["j"].setdefault(reparer_texte(pj["name"]), [0, 0, 0, 0])
                    x[0] += 1
                    x[1] += 1 if str(num).isdigit() and int(num) <= 15 else 0
                    x[2] += len(pj.get("yellows") or [])
                    x[3] += len(pj.get("reds") or [])
    return res, joueurs, fiches, stats


def rugby_data(etat_rd):
    """Renvoie la liste compacte, relue seulement si le dépôt a changé."""
    chemin_cache = os.path.join(ETAT, "rd-compact.json.gz")
    chemin_joueurs = os.path.join(ETAT, "rd-joueurs.json.gz")
    chemin_fiches = os.path.join(ETAT, "rd-fiches.json.gz")

    def lire_caches():
        with gzip.open(chemin_cache, "rt", encoding="utf-8") as f:
            lignes = json.load(f)
        jr, fi = {}, {}
        if os.path.exists(chemin_joueurs):
            with gzip.open(chemin_joueurs, "rt", encoding="utf-8") as f:
                jr = json.load(f)
        if os.path.exists(chemin_fiches):
            with gzip.open(chemin_fiches, "rt", encoding="utf-8") as f:
                fi = json.load(f)
        return lignes, jr, fi

    tete = rd_tete()
    if tete and tete == etat_rd.get("tete") and all(os.path.exists(c) for c in (chemin_cache, chemin_joueurs, chemin_fiches)):
        J.info(f"rugby-data inchangé ({tete[:7]}) : copie locale")
        lignes, jr, fi = lire_caches()
        return lignes, jr, fi, False
    local = os.environ.get("RD_LOCAL")
    tmp = None
    try:
        if local:
            dossier = os.path.join(local, "json")
        else:
            tmp = tempfile.mkdtemp()
            J.info("rugby-data : clonage partiel du dossier json")
            subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", RD_DEPOT, tmp],
                           check=True, timeout=600)
            subprocess.run(["git", "-C", tmp, "sparse-checkout", "set", "json"], check=True, timeout=900)
            dossier = os.path.join(tmp, "json")
        lignes, jr, fi, stats = rd_lire(dossier)
    except Exception as e:
        J.alerte(f"rugby-data illisible ({type(e).__name__}) : copie précédente conservée")
        if os.path.exists(chemin_cache):
            lignes, jr, fi = lire_caches()
            return lignes, jr, fi, False
        return [], {}, {}, False
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(ETAT, exist_ok=True)
    with gzip.open(chemin_cache, "wt", encoding="utf-8", compresslevel=9) as f:
        json.dump(lignes, f, ensure_ascii=False, separators=(",", ":"))
    with gzip.open(chemin_joueurs, "wt", encoding="utf-8", compresslevel=9) as f:
        json.dump(jr, f, ensure_ascii=False, separators=(",", ":"))
    with gzip.open(chemin_fiches, "wt", encoding="utf-8", compresslevel=9) as f:
        json.dump(fi, f, ensure_ascii=False, separators=(",", ":"))
    etat_rd["tete"] = tete
    etat_rd["lu"] = datetime.now(timezone.utc).isoformat()[:16]
    J.info("rugby-data relu : " + ", ".join(f"{k}={v}" for k, v in sorted(stats.items())))
    return lignes, jr, fi, True


# ---------------------------------------------------------------- fusion
def lire_corrections():
    """etat/corrections-scores.json : scores officiels vérifiés à la main, pour départager les sources."""
    res = {}
    for c in (lire_json(os.path.join(ETAT, "corrections-scores.json"), {}) or {}).get("corrections", []):
        try:
            cle = (c["competition"], c["date"], norm(c["domicile"]), norm(c["exterieur"]))
            res[cle] = {"score": [int(c["score"][0]), int(c["score"][1])], "source": c.get("source", ""), "c": c}
        except (KeyError, ValueError, TypeError, IndexError):
            J.alerte(f"Correction illisible : {c}")
    return res


def fusionner(store, rd, alias_manuels, faits, stats, corrections):
    """Construit les matchs de l'appli.
    Clé d'équipe : « h<id> » (Highlightly) ou « r:<nom normalisé> » (rugby-data seul).
    Pour une compétition-saison couverte par Highlightly, la base est Highlightly ; rugby-data n'apporte
    que les essais (si le score concorde) et ses écarts sont signalés. Sinon, la base est rugby-data."""
    compte_noms = Counter(norm(n) for n in store["equipes"].values() if n)
    noms_hl = {norm(n): int(i) for i, n in store["equipes"].items() if n and compte_noms[norm(n)] == 1}
    # index Highlightly par (compétition, jour, score) pour apprendre les correspondances de noms
    idx = defaultdict(list)
    for code, ms in store["matchs"].items():
        for mid, v in ms.items():
            if v[7] == "T":
                idx[(code, v[0][:10], v[5], v[6])].append((mid, v))
    votes = defaultdict(Counter)
    for code, jour, dom, ext, sd, se, *_ in rd:
        if sd is None:
            continue
        cands = []
        for d in (0, -1, 1):
            j = (date.fromisoformat(jour[:10]) + timedelta(days=d)).isoformat()
            cands += idx.get((code, j, sd, se), [])
        if len(cands) == 1:
            v = cands[0][1]
            votes[norm(dom)][v[3]] += 1
            votes[norm(ext)][v[4]] += 1
    appris = {}
    for n, c in votes.items():
        (hid, k), tot = c.most_common(1)[0], sum(c.values())
        if k >= 2 and k / tot >= 0.8:
            appris[n] = hid

    def cle_rd(nom):
        n = norm(nom)
        if n in alias_manuels:
            return alias_manuels[n]
        if n in appris:
            return f"h{appris[n]}"
        if n in noms_hl:
            return f"h{noms_hl[n]}"
        return f"r:{n}"

    # compétition-saison entièrement lue chez Highlightly (rattrapage fait) : rugby-data n'y ajoute rien
    couvert = set()
    for cle in faits:
        hid, s = cle.split(":")
        if int(hid) in PAR_HL:
            couvert.add((PAR_HL[int(hid)], int(s)))

    matchs = defaultdict(list)       # code -> lignes
    noms_rd = {}
    inconnus = Counter()
    # index Highlightly (compétition, jour, équipes) pour rattacher les matchs rugby-data
    par_equipes = {}
    for code, ms in store["matchs"].items():
        for mid, v in ms.items():
            par_equipes[(code, v[0][:10], f"h{v[3]}", f"h{v[4]}")] = mid
    rattaches = {}                   # mid -> (essais_d, essais_e)
    douteux = {}                     # mid -> score rugby-data (désaccord : match exclu des statistiques)
    corriges = {}                    # mid -> (correction, score écarté, essais)
    completes = {}                   # mid -> (sd, se, ed, ee) : match passé sans score chez Highlightly
    non_retrouves = Counter()
    exemples_non_retrouves = []
    hier = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
    ecarts = []
    lien = {}                        # identifiant du match dans l'appli -> identifiant de la fiche rugby-data
    for code, jour, dom, ext, sd, se, ed, ee, prefixe in rd:
        kd, ke = cle_rd(dom), cle_rd(ext)
        ident = ident_rd(code, jour, dom, ext)
        for k, nom in ((kd, dom), (ke, ext)):
            if k.startswith("r:"):
                noms_rd[k] = nom
                inconnus[(nom, code)] += 1
        an = annee_saison(code, jour)
        mid = None
        for d in (0, -1, 1):
            j = (date.fromisoformat(jour[:10]) + timedelta(days=d)).isoformat()
            mid = par_equipes.get((code, j, kd, ke))
            if mid:
                break
        if mid:
            lien[f"h{mid}"] = ident
            v = store["matchs"][code][mid]
            if v[7] == "T" and sd is not None and (v[5], v[6]) != (sd, se):
                corr = corrections.get((code, jour[:10], norm(dom), norm(ext)))
                if corr and corr["score"] in ([v[5], v[6]], [sd, se]):
                    # score officiel vérifié : il départage les deux sources
                    bon_rd = corr["score"] == [sd, se]
                    corriges[mid] = (corr, [sd, se] if not bon_rd else [v[5], v[6]],
                                     (ed, ee) if bon_rd else (None, None))
                    corr["utilisee"] = True
                    stats["scores_corriges_par_source_officielle"] += 1
                    continue
                if corr:
                    corr["utilisee"] = True
                    J.alerte(f"Correction ignorée ({corr['score'][0]}-{corr['score'][1]}) : ni Highlightly "
                             f"({v[5]}-{v[6]}) ni rugby-data ({sd}-{se}) ne donnent ce score, {dom} - {ext} du {jour[:10]}")
                ecarts.append(f"{PAR_CODE[code][1]} {jour[:10]} {dom} - {ext} : Highlightly {v[5]}-{v[6]}, rugby-data {sd}-{se}")
                stats["ecarts_de_score"] += 1
                douteux[mid] = [sd, se]
                continue
            if v[7] in ("A", "E", "X") and sd is not None and v[0][:10] <= hier:
                completes[mid] = (sd, se, ed, ee)        # Highlightly sans score, rugby-data en a un
                stats["score_complete_par_rugby_data"] += 1
            elif ed is not None and v[7] == "T":
                rattaches[mid] = (ed, ee)
            stats["rd_rattache_a_hl"] += 1
        elif (code, an) in couvert and (sd is None or any(
                idx.get((code, (date.fromisoformat(jour[:10]) + timedelta(days=d)).isoformat(), sd, se))
                for d in (0, -1, 1))):
            # saison lue chez Highlightly : match à venir (sans score), ou même jour et même score chez
            # Highlightly sous d'autres noms (doublon probable) -> non ajouté
            if sd is None:
                stats["rd_a_venir_non_ajoute"] += 1
                continue
            stats["rd_doublon_probable_non_ajoute"] += 1
            # même match sous un autre nom d'équipe : sa fiche (compositions, marqueurs) est rattachée au match Highlightly
            cands = [c for d in (0, -1, 1)
                     for c in idx.get((code, (date.fromisoformat(jour[:10]) + timedelta(days=d)).isoformat(), sd, se), [])]
            if len(cands) == 1 and f"h{cands[0][0]}" not in lien:
                lien[f"h{cands[0][0]}"] = ident
                stats["fiches_rattachees_a_un_doublon"] += 1
            non_retrouves[(code, libelle_saison(code, an))] += 1
            if len(exemples_non_retrouves) < 25:
                exemples_non_retrouves.append(f"{PAR_CODE[code][1]} {jour[:10]} {dom} - {ext} ({sd}-{se})"
                                              f"{'' if not (kd.startswith('r:') or ke.startswith('r:')) else ' [équipe non rattachée]'}")
        else:
            if (code, an) in couvert:
                stats["rd_trou_highlightly_comble"] += 1    # match joué absent de Highlightly
            lien[ident] = ident
            matchs[code].append([ident, jour, libelle_saison(code, an), None, kd, ke,
                                 sd, se, "T" if sd is not None else "X", ed, ee, "r", None])
            stats["rd_seul"] += 1
    for code, ms in store["matchs"].items():
        for mid, v in ms.items():
            ed, ee = rattaches.get(mid, (None, None))
            saison = libelle_saison(code, int(v[1])) if v[1] is not None else None
            sd, se, etat, src, autre = v[5], v[6], v[7], ("hr" if mid in rattaches else "h"), None
            if mid in corriges:
                corr, ecarte, (ed, ee) = corriges[mid]
                sd, se, etat, src, autre = corr["score"][0], corr["score"][1], "T", "o", ecarte
            elif mid in douteux:
                etat, autre = "D", douteux[mid]          # « D » : sources en désaccord, exclu des statistiques
            elif mid in completes:
                sd, se, ed, ee = completes[mid]
                etat, src = "T", "r"
            matchs[code].append([f"h{mid}", v[0], saison, v[2], f"h{v[3]}", f"h{v[4]}", sd, se, etat, ed, ee,
                                 src, autre])
    for code in matchs:
        matchs[code].sort(key=lambda r: r[1])
    equipes = {f"h{i}": n for i, n in store["equipes"].items()}
    equipes.update(noms_rd)
    stats["noms_appris"] = len(appris)
    stats["matchs_score_incertain"] = len(douteux)
    J.chiffres["non_retrouves"] = (non_retrouves, exemples_non_retrouves)
    return matchs, equipes, ecarts, inconnus, cle_rd, lien


def assembler_joueurs(store, rd_joueurs, cle_rd, stats):
    """Joueurs par équipe, compétition et saison : joueurs inscrits sur au moins une feuille de match.
    Source retenue pour une équipe-saison : celle qui a le plus de feuilles (Highlightly à égalité)."""
    hl = {}
    for code, ms in store["matchs"].items():
        for mid, v in ms.items():
            f = (store.get("feuilles") or {}).get(mid)
            if not f or f.get("vide") or v[1] is None:
                continue
            saison = libelle_saison(code, int(v[1]))
            for cote, eq in (("d", v[3]), ("e", v[4])):
                lst = f.get(cote) or []
                if not lst:
                    continue
                g = hl.setdefault((code, saison, f"h{eq}"), {"feuilles": 0, "j": {}})
                g["feuilles"] += 1
                for num, nom, poste, naiss, taille, pays, tit in lst:
                    x = g["j"].setdefault(nom, {"postes": Counter(), "naissance": naiss, "taille": taille,
                                                "pays": pays, "feuilles": 0, "titulaire": 0})
                    x["feuilles"] += 1
                    x["titulaire"] += tit
                    if poste:
                        x["postes"][poste] += 1
                    x["naissance"] = x["naissance"] or naiss
                    x["taille"] = x["taille"] or taille
                    x["pays"] = x["pays"] or pays
    rdg = {}
    for cle, g in (rd_joueurs or {}).items():
        code, saison, nom_eq = cle.split("|", 2)
        rdg[(code, saison, cle_rd(nom_eq))] = g
    sortie = defaultdict(dict)    # code -> {équipe: {saison: {...}}}
    for k in set(hl) | set(rdg):
        code, saison, eq = k
        h, r = hl.get(k), rdg.get(k)
        lh = {norm(nom): [nom, x["postes"].most_common(1)[0][0] if x["postes"] else None, x["naissance"], x["taille"],
                          x["pays"], x["feuilles"], x["titulaire"], None, None] for nom, x in (h or {"j": {}})["j"].items()}
        lr = {norm(nom): [nom, None, None, None, None, x[0], x[1], x[2], x[3]] for nom, x in (r or {"j": {}})["j"].items()}
        if h and (not r or h["feuilles"] >= r["feuilles"]):
            base, autre, bloc = lh, lr, {"source": "h", "feuilles": h["feuilles"]}
            stats["joueurs_equipes_saisons_highlightly"] += 1
        else:
            base, autre, bloc = lr, lh, {"source": "r", "feuilles": r["feuilles"]}
            stats["joueurs_equipes_saisons_rugby_data"] += 1
        # l'autre source complète les champs vides du même joueur (même nom) ; les comptes restent ceux de la base
        for n, ligne in base.items():
            o = autre.get(n)
            if o:
                for i in (1, 2, 3, 4, 7, 8):
                    if ligne[i] is None and o[i] is not None:
                        ligne[i] = o[i]
                stats["joueurs_completes_par_l_autre_source"] += 1
        bloc["joueurs"] = list(base.values())
        bloc["joueurs"].sort(key=lambda l: (-l[5], l[0]))
        sortie[code].setdefault(eq, {})[saison] = bloc
    return sortie


# ---------------------------------------------------------------- fiches de match, statistiques de joueurs, records
SEUIL_APPROCHE = 0.95      # « proche d'un record » : 95 % du record [toi, 28/12/2026]
COUVERTURE_MIN = 0.80      # une saison compte pour les records de joueurs si 80 % de ses matchs ont la donnée
POINTS_MARQUE = {"E": 5, "T": 2, "P": 3, "D": 3}


def nom_fichier_saison(saison):
    return re.sub(r"[^0-9A-Za-z-]+", "_", str(saison or "inconnue"))


def construire_fiches(matchs, lien, rd_fiches, store, stats):
    """Fiches par (compétition, saison) : {id du match dans l'appli: fiche}.
    Compositions : [numéro, nom, entrées, sorties, jaunes, rouges, poste, pays] ; marqueurs : [minute, type, joueur, valeur]."""
    feuilles = store.get("feuilles") or {}
    sortie = defaultdict(dict)
    for code, lignes in matchs.items():
        for l in lignes:
            mid, saison = l[0], l[2]
            f, src = {}, []
            rf = rd_fiches.get(lien.get(mid)) if lien.get(mid) else None
            if rf:
                f.update(rf)
                src.append("r")
            if mid.startswith("h"):
                hf = feuilles.get(mid[1:])
                if hf and not hf.get("vide"):
                    src.append("h")
                    if hf.get("arbitre"):
                        f["arbitre"] = hf["arbitre"]
                    if hf.get("stade") and not f.get("s"):
                        f["s"] = hf["stade"]
                    postes = {norm(x[1]): (x[2], x[5]) for cote in ("d", "e") for x in hf.get(cote) or []}
                    for cote in ("d", "e"):
                        if f.get(cote):              # composition rugby-data : on complète poste et pays
                            f[cote] = [r[:6] + list(postes.get(norm(r[1]), (None, None))) for r in f[cote]]
                        elif hf.get(cote):
                            f[cote] = [[x[0], x[1], None, None, None, None, x[2], x[5]] for x in hf[cote]]
            if f and any(k in f for k in ("d", "e", "md", "me")):
                f["src"] = "".join(src)
                sortie[(code, saison)][mid] = f
                stats["fiches_de_match"] += 1
    return sortie


def minutes_jouees(entrees, sorties):
    """Minutes d'après les entrées et sorties (80 minutes si pas de sortie notée) ; None si inconnu."""
    if entrees is None:
        return None
    total = 0
    for i, debut in enumerate(entrees):
        fin = sorties[i] if i < len(sorties) else 80
        if isinstance(debut, (int, float)) and isinstance(fin, (int, float)) and fin >= debut:
            total += min(fin, 80) - min(debut, 80)
    return int(total)


NOMS_NON_JOUEURS = {"penalty", "penalty try", "pen try", "penalty trys", "essai de penalite", "team", "unknown"}


def correspondance_noms(noms):
    """Rapproche, dans une même équipe et une même saison, un nom abrégé (« Smith », « S. Williams ») du seul nom
    complet compatible (« Aaron Smith », « Shane Williams »). Sans candidat unique, le nom reste tel quel (déduit)."""
    complets = [n for n in noms if len(n.split()) >= 2 and len(n.split()[0]) > 1]
    res = {}
    for n in noms:
        t = n.split()
        if n in complets and not (len(t) == 2 and len(t[0]) == 1):
            continue
        cands = set()
        lectures = [(None, t)]
        if len(t) >= 2 and len(t[0]) == 1:
            lectures.append((t[0], t[1:]))
        for initiale, nom in lectures:
            for f in complets:
                ft = f.split()
                if f != n and len(ft) > len(nom) and ft[-len(nom):] == nom and (initiale is None or ft[0][0] == initiale):
                    cands.add(f)
        if len(cands) == 1:
            res[n] = cands.pop()
    return res


def statistiques_joueurs(matchs, fiches, stats):
    """Comptes par joueur à partir des fiches des matchs terminés (scores incertains, attribués, reportés exclus).
    Renvoie (agg, par_match, couverture)."""
    noms_eq = defaultdict(set)
    for code, lignes in matchs.items():
        for l in lignes:
            f = fiches.get((code, l[2]), {}).get(l[0]) if l[8] == "T" else None
            for cote, cm, eq in (("d", "md", l[4]), ("e", "me", l[5])):
                for r in (f or {}).get(cote) or []:
                    noms_eq[(code, l[2], eq)].add(norm(r[1]))
                for x in (f or {}).get(cm) or []:
                    if x[2] and norm(x[2]) not in NOMS_NON_JOUEURS:
                        noms_eq[(code, l[2], eq)].add(norm(x[2]))
    corresp = {k: correspondance_noms(v) for k, v in noms_eq.items()}
    stats["noms_abreges_rapproches"] = sum(len(v) for v in corresp.values())
    noms_complets = {}
    agg = {}            # (code, saison, équipe, nom normalisé) -> compteurs
    par_match = []      # (code, saison, équipe, nom, id match, date, essais, points)
    couverture = defaultdict(lambda: [0, 0, 0])   # (code, saison) -> [matchs terminés, avec compositions, avec marqueurs]
    for code, lignes in matchs.items():
        for l in lignes:
            mid, jour, saison, etat = l[0], l[1], l[2], l[8]
            if etat != "T":
                continue
            c = couverture[(code, saison)]
            c[0] += 1
            f = fiches.get((code, saison), {}).get(mid)
            if not f:
                continue
            if f.get("d") and f.get("e"):
                c[1] += 1
            if any(x[2] for x in (f.get("md") or []) + (f.get("me") or [])):
                c[2] += 1
            for cote, cm, eq in (("d", "md", l[4]), ("e", "me", l[5])):
                vus = {}
                cm_eq = corresp.get((code, saison, eq), {})
                for r in f.get(cote) or []:
                    n = cm_eq.get(norm(r[1]), norm(r[1]))
                    noms_complets.setdefault((code, saison, eq, n), r[1])
                    x = agg.setdefault((code, saison, eq, n), {"nom": r[1], "feuilles": 0, "tit": 0, "minutes": 0,
                                                                 "E": 0, "T": 0, "P": 0, "D": 0, "pts": 0})
                    x["feuilles"] += 1
                    x["tit"] += 1 if isinstance(r[0], int) and r[0] <= 15 else 0
                    m = minutes_jouees(r[2], r[3] or [])
                    x["minutes"] += m or 0
                    x["min_inconnues"] = x.get("min_inconnues", 0) + (1 if m is None else 0)
                    vus[n] = [r[1], 0, 0]
                for minute, t, joueur, valeur in f.get(cm) or []:
                    if not joueur or t not in POINTS_MARQUE or norm(joueur) in NOMS_NON_JOUEURS:
                        continue
                    n = cm_eq.get(norm(joueur), norm(joueur))
                    if n != norm(joueur):
                        stats["marques_rattachees_a_un_nom_complet"] += 1
                    x = agg.setdefault((code, saison, eq, n), {"nom": joueur, "feuilles": 0, "tit": 0, "minutes": 0,
                                                                 "E": 0, "T": 0, "P": 0, "D": 0, "pts": 0})
                    pts = valeur if isinstance(valeur, int) else POINTS_MARQUE[t]
                    x[t] += 1
                    x["pts"] += pts
                    v = vus.setdefault(n, [noms_complets.get((code, saison, eq, n), joueur), 0, 0])
                    v[1] += 1 if t == "E" else 0
                    v[2] += pts
                for n, (nom, essais, pts) in vus.items():
                    if essais or pts:
                        par_match.append((code, saison, eq, nom, mid, jour[:10], essais, pts))
    return agg, par_match, couverture


def calculer_records(matchs, agg, par_match, couverture, equipes, aujourdhui):
    """Records de la base par compétition (pas des records officiels) et approches à 95 %."""
    res = {}
    recent = (aujourdhui - timedelta(days=400)).isoformat()
    for code, *_ in COMPETITIONS:
        lignes = matchs.get(code, [])
        if not lignes:
            continue
        cov = {s: c for (k, s), c in couverture.items() if k == code}
        compo_ok = {s for s, c in cov.items() if c[0] and c[1] / c[0] >= COUVERTURE_MIN}
        marq_ok = {s for s, c in cov.items() if c[0] and c[2] / c[0] >= COUVERTURE_MIN}
        saisons_ordre = sorted({l[2] for l in lignes if l[2]})
        en_cours = max((l[2] for l in lignes if l[2] and l[1][:10] >= recent and l[1][:10] <= aujourdhui.isoformat()),
                       default=None)
        actifs = {n for (k, s, eq, n), x in agg.items() if k == code and s == en_cours}
        bloc = {"couverture_compositions": sorted(compo_ok), "couverture_marqueurs": sorted(marq_ok),
                "saison_en_cours": en_cours, "records": [], "approches": []}

        def periode(ens):
            return {"debut": min(ens), "fin": max(ens), "saisons": len(ens)} if ens else None

        def ajouter(type_, libelle, classement, per, unite, approche=None):
            """classement : liste triée (valeur, nom, détail) ; approche : {nom normalisé: (valeur, nom)} des actifs."""
            if not classement or classement[0][0] <= 0:
                return
            rec = classement[0][0]
            bloc["records"].append({"type": type_, "libelle": libelle, "unite": unite, "valeur": rec, "periode": per,
                                    "detenteurs": [dict(nom=n, **d) for v, n, d in classement if v == rec][:5],
                                    "suivants": [dict(valeur=v, nom=n, **d) for v, n, d in classement[:10]]})
            for n, (val, nom, d) in (approche or {}).items():
                if val >= SEUIL_APPROCHE * rec:
                    bloc["approches"].append(dict(type=type_, libelle=libelle, nom=nom, valeur=val, record=rec,
                                                  ecart=rec - val, detenteur=(val >= rec), **d))

        # joueurs, carrière (saisons couvertes seulement)
        carr = defaultdict(lambda: {"nom": None, "feuilles": 0, "E": 0, "pts": 0, "eq": Counter()})
        for (k, s, eq, n), x in agg.items():
            if k != code:
                continue
            c = carr[n]
            c["nom"] = c["nom"] or x["nom"]
            if s in compo_ok:
                c["feuilles"] += x["feuilles"]
            if s in marq_ok:
                c["E"] += x["E"]
                c["pts"] += x["pts"]
            c["eq"][eq] += x["feuilles"] or 1
        for cle, lib, ens, un in (("feuilles", "Feuilles de match en carrière", compo_ok, "feuilles"),
                                  ("E", "Essais en carrière", marq_ok, "essais"), ("pts", "Points en carrière", marq_ok, "points")):
            cl = sorted(((c[cle], c["nom"], {"equipe": equipes.get(c["eq"].most_common(1)[0][0]) if c["eq"] else None})
                         for c in carr.values()), key=lambda t: (-t[0], t[1] or ""))
            appr = {n: (carr[n][cle], carr[n]["nom"], {}) for n in actifs if n in carr}
            ajouter("joueur_carriere_" + cle, lib, cl, periode(ens), un, appr)
        # joueurs, saison
        sais = defaultdict(lambda: {"nom": None, "E": 0, "pts": 0, "eq": None})
        for (k, s, eq, n), x in agg.items():
            if k == code and s in marq_ok:
                c = sais[(s, n)]
                c["nom"], c["eq"] = c["nom"] or x["nom"], eq
                c["E"] += x["E"]
                c["pts"] += x["pts"]
        for cle, lib, un in (("E", "Essais sur une saison", "essais"), ("pts", "Points sur une saison", "points")):
            cl = sorted(((c[cle], c["nom"], {"saison": s, "equipe": equipes.get(c["eq"])}) for (s, n), c in sais.items()),
                        key=lambda t: (-t[0], t[1] or ""))
            appr = {n: (c[cle], c["nom"], {"saison": s}) for (s, n), c in sais.items() if s == en_cours}
            ajouter("joueur_saison_" + cle, lib, cl, periode(marq_ok), un, appr)
        # joueurs, match
        for idx, lib, un in ((6, "Essais dans un match", "essais"), (7, "Points dans un match", "points")):
            cl = sorted(((t[idx], t[3], {"match": t[4], "date": t[5], "saison": t[1], "equipe": equipes.get(t[2])})
                         for t in par_match if t[0] == code and t[1] in marq_ok), key=lambda t: (-t[0], t[2]["date"]))
            ajouter("joueur_match_" + ("E" if idx == 6 else "pts"), lib, cl, periode(marq_ok), un)
        # équipes (tous les matchs terminés au score connu)
        termines = [l for l in lignes if l[8] == "T" and l[6] is not None and l[7] is not None]
        saisons_scores = {l[2] for l in termines if l[2]}
        ecarts_, points_ = [], []
        for l in termines:
            gagnant, perdant, sg, sp = (l[4], l[5], l[6], l[7]) if l[6] >= l[7] else (l[5], l[4], l[7], l[6])
            if sg > sp:
                ecarts_.append((sg - sp, equipes.get(gagnant), {"match": l[0], "date": l[1][:10], "saison": l[2],
                                                                "score": f"{l[6]}-{l[7]}", "adversaire": equipes.get(perdant)}))
            for eq, adv, pts in ((l[4], l[5], l[6]), (l[5], l[4], l[7])):
                points_.append((pts, equipes.get(eq), {"match": l[0], "date": l[1][:10], "saison": l[2],
                                                       "score": f"{l[6]}-{l[7]}", "adversaire": equipes.get(adv)}))
        ajouter("equipe_plus_large_victoire", "Plus large victoire", sorted(ecarts_, key=lambda t: (-t[0], t[2]["date"])),
                periode(saisons_scores), "points d'écart")
        ajouter("equipe_points_match", "Plus de points dans un match", sorted(points_, key=lambda t: (-t[0], t[2]["date"])),
                periode(saisons_scores), "points")
        series, en_cours_serie = [], {}
        par_eq = defaultdict(list)
        for l in sorted(lignes, key=lambda x: x[1]):
            if l[8] in ("T", "D"):
                for eq, a, b in ((l[4], l[6], l[7]), (l[5], l[7], l[6])):
                    gagne = l[8] == "T" and a is not None and b is not None and a > b
                    par_eq[eq].append((gagne, l[1][:10], l[2]))
        for eq, ms in par_eq.items():
            n, debut = 0, None
            for gagne, jour, s in ms:
                if gagne:
                    n, debut = n + 1, debut or jour
                    fin = jour
                else:
                    if n:
                        series.append((n, equipes.get(eq), {"debut": debut, "fin": fin}))
                    n, debut = 0, None
            if n:
                series.append((n, equipes.get(eq), {"debut": debut, "fin": fin, "en_cours": True}))
                if ms[-1][1] >= recent:
                    en_cours_serie[eq] = (n, equipes.get(eq), {"debut": debut})
        ajouter("equipe_serie_victoires", "Plus longue série de victoires", sorted(series, key=lambda t: (-t[0], t[2]["debut"])),
                periode(saisons_scores), "victoires", en_cours_serie)
        bloc["approches"].sort(key=lambda a: (a["type"], -a["valeur"], a["nom"] or ""))
        res[code] = bloc
    return res


# ---------------------------------------------------------------- programme principal
def main():
    os.chdir(RACINE)
    debut = datetime.now(timezone.utc)
    stats = Counter()
    etat_ok = "OK"
    if not CODE or not re.fullmatch(r"\d{8}", CODE):
        J.alerte("Secret CODE_TML absent ou différent de 8 chiffres : rien n'est écrit (données Highlightly à chiffrer)")
        etat_ok = "ARRÊT"
    sel = sel_commun()
    empreintes = lire_json(os.path.join(ETAT, "empreintes.json"), {}) or {}
    etat_bf = lire_json(os.path.join(ETAT, "hl-rattrapage.json"), {}) or {}
    etat_rd = lire_json(os.path.join(ETAT, "rd.json"), {}) or {}
    alias = {norm(k): v for k, v in (lire_json(os.path.join(ETAT, "alias-equipes.json"), {}) or {}).items()
             if not k.startswith("_")}

    hl = Highlightly()
    store = {"matchs": {}, "equipes": {}, "classements": {}}
    if etat_ok == "OK":
        store = lire_chiffre(os.path.join(ETAT, "hl-base.json"), store)   # exception si le code a changé
        if HL_CLE:
            collecter_highlightly(hl, store, etat_bf, stats)
        else:
            J.alerte("Secret HIGHLIGHTLY_KEY absent : étape Highlightly sautée")
    rd, rd_joueurs, rd_fiches, rd_relu = rugby_data(etat_rd)

    if etat_ok == "OK":
        ecrire_chiffre_si_change(os.path.join(ETAT, "hl-base.json"), store, sel, empreintes)
        corrections = lire_corrections()
        matchs, equipes, ecarts, inconnus, cle_rd, lien = fusionner(store, rd, alias, etat_bf.get("faits", {}), stats,
                                                                    corrections)
        for corr in corrections.values():
            if not corr.get("utilisee"):
                c = corr["c"]
                J.alerte(f"Correction sans désaccord correspondant (date ou noms différents ?) : "
                         f"{c.get('domicile')} - {c.get('exterieur')} du {c.get('date')}")
        fichiers = {}
        for code, lignes in matchs.items():
            e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, f"matchs-{code}.json"),
                                            {"v": 1, "champs": ["id", "date", "saison", "journee", "dom", "ext",
                                                                "score_dom", "score_ext", "etat", "essais_dom",
                                                                "essais_ext", "source", "score_autre_source"],
                                             "etats": {"T": "terminé", "A": "à venir", "E": "en cours",
                                                       "R": "reporté ou annulé", "D": "score incertain (sources en désaccord)",
                                                       "F": "attribué sur tapis vert (exclu des statistiques de score)",
                                                       "X": "inconnu"},
                                             "sources": {"h": "Highlightly", "r": "rugby-data", "hr": "les deux, concordantes",
                                                         "o": "score officiel vérifié (corrections-scores.json)"},
                                             "matchs": lignes},
                                            sel, empreintes)
            fichiers[f"matchs-{code}.json"] = e
        e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, "equipes.json"), {"v": 1, "equipes": equipes}, sel, empreintes)
        fichiers["equipes.json"] = e
        fiches = construire_fiches(matchs, lien, rd_fiches, store, stats)
        agg, par_match, couverture = statistiques_joueurs(matchs, fiches, stats)
        joueurs = assembler_joueurs(store, rd_joueurs, cle_rd, stats)
        index_joueurs = {}
        for code, par_eq in sorted(joueurs.items()):
            for eq, par_s in sorted(par_eq.items()):
                for saison, bloc in sorted(par_s.items(), key=lambda kv: str(kv[0]), reverse=True):
                    for ligne in bloc["joueurs"]:
                        x = agg.get((code, saison, eq, norm(ligne[0])))
                        mins = x["minutes"] if x and x.get("min_inconnues", 0) < x["feuilles"] else None
                        ligne += ([mins, x["E"], x["T"], x["P"], x["D"], x["pts"]] if x else [None] * 6)
                        ij = index_joueurs.setdefault(norm(ligne[0]), {"nom": ligne[0], "pays": None, "naissance": None,
                                                                         "equipes": []})
                        ij["pays"] = ij["pays"] or ligne[4]
                        ij["naissance"] = ij["naissance"] or ligne[2]
                        ij["equipes"].append([code, saison, eq])
        for code, par_eq in joueurs.items():
            e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, f"joueurs-{code}.json"), {
                "v": 2, "champs": ["nom", "poste", "naissance", "taille_cm", "pays", "feuilles_de_match",
                                   "titularisations", "cartons_jaunes", "cartons_rouges", "minutes", "essais",
                                   "transformations", "penalites", "drops", "points"],
                "note_stats": "Minutes, essais, transformations, pénalités, drops et points : d'après les fiches de match "
                              "des matchs terminés (compositions et marqueurs de rugby-data) ; vides si la source n'en a pas.",
                "sources": {"h": "Highlightly (feuilles de match)", "r": "rugby-data (compositions)"},
                "note": "Joueurs inscrits sur au moins une feuille de match de la saison ; pas un effectif officiel.",
                "equipes": par_eq}, sel, empreintes)
            fichiers[f"joueurs-{code}.json"] = e
        for ij in index_joueurs.values():
            ij["equipes"].sort(key=lambda t: (t[1] or "", t[0], t[2]), reverse=True)
        e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, "joueurs-index.json"), {
            "v": 1, "note": "Recherche par nom, nationalité ou club. Joueurs identifiés par leur nom : deux homonymes "
                            "peuvent être confondus. Nationalité connue seulement si une source la donne.",
            "joueurs": sorted(index_joueurs.values(), key=lambda j: norm(j["nom"]))}, sel, empreintes)
        fichiers["joueurs-index.json"] = e
        liste_fiches = defaultdict(list)
        for (code, saison), par_m in sorted(fiches.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
            nom = f"fiches-{code}-{nom_fichier_saison(saison)}.json"
            e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, nom), {
                "v": 1, "competition": code, "saison": saison,
                "champs_composition": ["numero", "nom", "entrees_minutes", "sorties_minutes", "jaunes_minutes",
                                       "rouges_minutes", "poste", "pays"],
                "champs_marqueurs": ["minute", "type", "joueur", "valeur"],
                "types": {"E": "essai", "EP": "essai de pénalité", "T": "transformation", "P": "pénalité", "D": "drop"},
                "cles": {"s": "stade", "a": "affluence", "j": "journée", "d": "composition domicile",
                         "e": "composition extérieur", "md": "marqueurs domicile", "me": "marqueurs extérieur",
                         "arbitre": "arbitre", "src": "sources (r rugby-data, h Highlightly)"},
                "fiches": par_m}, sel, empreintes)
            fichiers[nom] = e
            liste_fiches[code].append([saison, nom, len(par_m)])
        records = calculer_records(matchs, agg, par_match, couverture, equipes, debut.date())
        e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, "records.json"), {
            "v": 1, "seuil_approche": SEUIL_APPROCHE,
            "note": "Records calculés dans les données disponibles, sur la période indiquée : ce ne sont pas des records "
                    "officiels. Joueurs : saisons dont au moins 80 % des matchs ont compositions ou marqueurs.",
            "competitions": records}, sel, empreintes)
        fichiers["records.json"] = e
        J.chiffres["records"] = records
        J.chiffres["fiches"] = liste_fiches
        cls = {code: {s: dict(c, lignes_champs=["rang", "equipe", "joues", "victoires", "nuls", "defaites",
                                                 "points_pour", "points_contre", "points"],
                             groupes=[dict(g, lignes=[[r[0], f"h{r[1]}"] + r[2:] for r in g["lignes"]])
                                      for g in c["groupes"]])
                      for s, c in par.items()} for code, par in store["classements"].items()}
        e, _ = ecrire_chiffre_si_change(os.path.join(DONNEES, "classements.json"), {"v": 1, "classements": cls},
                                        sel, empreintes)
        fichiers["classements.json"] = e
        compte = {code: len(lignes) for code, lignes in matchs.items()}
        ecrire_json(os.path.join(DONNEES, "index.json"), {
            "version_collecteur": VERSION, "collecte": debut.isoformat()[:16] + "Z",
            "format_chiffrement": "h2h-tml-1", "fichiers": fichiers,
            "fiches": {code: [[s, nom, n] for s, nom, n in lst] for code, lst in liste_fiches.items()},
            "competitions": [{"code": c[0], "nom": c[1], "zone": c[2], "type_saison": c[5],
                              "matchs": compte.get(c[0], 0)} for c in COMPETITIONS],
            "sources": ["Highlightly Rugby API (chiffré)", "rugby-data (MIT)"]}, compact=False)
        ecrire_json(os.path.join(ETAT, "empreintes.json"), empreintes, compact=False)
        ecrire_json(os.path.join(ETAT, "hl-rattrapage.json"), etat_bf, compact=False)
        ecrire_json(os.path.join(ETAT, "rd.json"), etat_rd, compact=False)
        if not os.path.exists(os.path.join(ETAT, "alias-equipes.json")):
            ecrire_json(os.path.join(ETAT, "alias-equipes.json"),
                        {"_mode_emploi": "nom rugby-data -> clé d'équipe Highlightly (ex. \"Stade Francais\": \"h12345\")"},
                        compact=False)
        ecrire_texte(os.path.join(RACINE, "README.md"), README)
    else:
        matchs, ecarts, inconnus = {}, [], Counter()

    # ------------------------------------------------------------ rapport
    if hl.erreurs:
        etat_ok = "OK avec alertes" if etat_ok == "OK" else etat_ok
    saisons = etat_bf.get("saisons", {})
    faits = etat_bf.get("faits", {})
    r = [f"# Rapport de collecte H2H Rugby", "",
         f"- Date : {debut.strftime('%d/%m/%Y %H:%M')} UTC, durée {time.time() - J.t0:.0f} s",
         f"- Version du collecteur : {VERSION}",
         f"- État : **{etat_ok}**",
         f"- Highlightly : {hl.appels} requêtes, quota restant {hl.restant} sur {hl.limite}"
         + (f", arrêt : {hl.arret}" if hl.arret else ""),
         f"- rugby-data : {'relu' if rd_relu else 'inchangé'} ({len(rd)} matchs dans le périmètre)", ""]
    if J.alertes:
        r += ["## Alertes", ""] + [f"- {a}" for a in J.alertes] + [""]
    r += ["## Matchs par compétition", "", "| Compétition | Matchs | dont Highlightly | dont rugby-data seul | Première date | Dernière date terminée | Historique Highlightly (saisons faites / disponibles) |",
          "|---|---|---|---|---|---|---|"]
    for code, nom, _, ids, _, _ in COMPETITIONS:
        ls = matchs.get(code, [])
        nh = sum(1 for x in ls if x[11] != "r")
        dates = [x[1][:10] for x in ls if x[1]]
        fini = [x[1][:10] for x in ls if x[8] == "T"]
        dispo = sorted({s for hid in ids for s in (saisons.get(str(hid)) or {}).get("saisons", []) if s >= PREMIERE_SAISON_HL})
        fait = sum(1 for hid in ids for s in dispo if f"{hid}:{s}" in faits)
        r.append(f"| {nom} | {len(ls)} | {nh} | {len(ls) - nh} | {min(dates) if dates else '-'} | "
                 f"{max(fini) if fini else '-'} | {fait} / {len(dispo) * len(ids) if dispo else '?'} |")
    r += ["", "## Fiches de match, joueurs et records", ""]
    fi = J.chiffres.get("fiches") or {}
    recs = J.chiffres.get("records") or {}
    r += ["| Compétition | Saisons avec fiches | Fiches | Compositions ≥ 80 % | Marqueurs ≥ 80 % | Records | Approches (95 %) |",
          "|---|---|---|---|---|---|---|"]
    for code, nom, *_ in COMPETITIONS:
        lst, rc = fi.get(code, []), recs.get(code) or {}
        cc, cm = rc.get("couverture_compositions") or [], rc.get("couverture_marqueurs") or []
        r.append(f"| {nom} | {len(lst)} | {sum(x[2] for x in lst)} | {(cc[0] + ' à ' + cc[-1]) if cc else '-'} | "
                 f"{(cm[0] + ' à ' + cm[-1]) if cm else '-'} | {len(rc.get('records') or [])} | {len(rc.get('approches') or [])} |")
    r += ["", "Aucun nom de joueur n'est écrit ici (le dépôt est public) : les records sont dans `donnees/records.json`, chiffré."]
    r += ["", "## Contrôles", ""]
    for k, v in sorted(stats.items()):
        if not k.startswith("hl_etat_inconnu:"):
            r.append(f"- {k} : {v}")
    inconnus_etat = {k.split(":", 1)[1]: v for k, v in stats.items() if k.startswith("hl_etat_inconnu:")}
    if inconnus_etat:
        r.append("- états de match inconnus : " + ", ".join(f"« {k} » ({v})" for k, v in inconnus_etat.items()))
    # contrôle de la convention de saison (année de la saison Highlightly contre date)
    controle = Counter()
    for code, ms in store["matchs"].items():
        for v in ms.values():
            if v[1] is not None and v[0][:10]:
                controle[(code, annee_saison(code, v[0][:10]) == int(v[1]))] += 1
    lignes = [f"{PAR_CODE[c][1]} : {controle[(c, False)]} sur {controle[(c, False)] + controle[(c, True)]}"
              for c in sorted({c for c, _ in controle}) if controle[(c, False)]]
    r.append("- saison Highlightly différente de la convention de date : " + ("; ".join(lignes) if lignes else "aucune"))
    n_corr = stats.get("scores_corriges_par_source_officielle", 0)
    r += ["", f"## Scores départagés par une source officielle vérifiée ({n_corr})", "",
          "Fichier `etat/corrections-scores.json`. Le score officiel n'est appliqué que s'il est celui de l'une des deux sources.", ""]
    r += ["", f"## Écarts de score entre les sources ({len(ecarts)})", "",
          "Ces matchs sont marqués « score incertain » et exclus des statistiques ; rien n'est tranché.", ""]
    r += [f"- {e}" for e in ecarts[:40]]
    nr, ex = J.chiffres.get("non_retrouves", (Counter(), []))
    r += ["", "## Feuilles de match (saison en cours)", "",
          f"- lues ce passage : {stats.get('feuilles_lues', 0)} ; vides : {stats.get('feuilles_vides', 0)} ; "
          f"restant à lire : {stats.get('feuilles_a_lire_apres', '?')} (sur {stats.get('feuilles_a_lire_avant', '?')})",
          f"- feuilles gardées au total : {sum(1 for f in (store.get('feuilles') or {}).values() if not f.get('vide'))}"]
    r += ["", f"## Matchs rugby-data écartés comme doublons probables ({sum(nr.values())})", "",
          "Saison lue chez Highlightly, même jour et même score sous d'autres noms d'équipe : non ajoutés. "
          f"Matchs joués absents de Highlightly, ajoutés depuis rugby-data : {stats.get('rd_trou_highlightly_comble', 0)}.", ""]
    r += [f"- {PAR_CODE[c][1]} {s} : {n}" for (c, s), n in sorted(nr.items())]
    if ex:
        r += ["", "Exemples :", ""] + [f"- {e}" for e in ex]
    r += ["", "## Noms rugby-data non rattachés à une équipe Highlightly (les 40 plus fréquents)", "",
          "Normal pour les équipes disparues ou absentes de Highlightly. Un nom qui correspond à une équipe actuelle "
          "s'ajoute dans `etat/alias-equipes.json`.", ""]
    r += [f"- {nom} ({PAR_CODE[c][1]}) : {n} matchs" for (nom, c), n in inconnus.most_common(40)]
    r += ["", "## Déroulement", "", "```"] + J.lignes + ["```", ""]
    ecrire_texte(os.path.join(RAPPORT, "rapport.md"), "\n".join(r))
    return 0 if etat_ok != "ARRÊT" else 1


if __name__ == "__main__":
    sys.exit(main())
