#!/usr/bin/env python3
"""H2H Rugby : collecteur d'actualités.

Lit une fois par jour les flux RSS des éditeurs dont les conditions d'utilisation ont été lues
et jugées compatibles (voir claude/etude-sources-rugby.md, § 10) et construit
donnees/actualites.json, chiffré au format h2h-tml-1 (même code que le reste).

Règles appliquées :
- on ne garde que le titre, la date, l'image fournie par le flux, le lien et la source,
  jamais le texte de l'article ;
- le classement est celui du flux d'origine (pays), sans analyse des titres ;
- la traduction n'est faite que pour les sources qui l'autorisent (RTÉ) ; pour les autres,
  le titre reste dans sa langue et l'appli propose la traduction de l'article par le lecteur ;
- robots.txt est vérifié à chaque lecture ; une lecture par flux et par jour ;
- rien de ce qui vient des flux n'est écrit en clair (ni données, ni rapport).
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import collecteur as C  # chiffrement, fichiers, sel : mêmes fonctions que le collecteur principal

VERSION = "1.0.0 du 24/12/2026"
UA = "h2h-rugby-actualites/" + VERSION.split()[0] + " (+https://github.com/denzelkurt-maker/h2h-rugby)"
FICHIER = os.path.join(C.DONNEES, "actualites.json")
DERNIERE = os.path.join(C.ETAT, "actualites-derniere.txt")
RAPPORT = os.path.join(C.RAPPORT, "actualites.md")

DUREE_JOURS = 14           # un article est gardé 14 jours
MAX_PAR_SOURCE = 60        # au plus 60 articles gardés par source
TAILLE_MAX = 3_000_000     # un flux de plus de 3 Mo est refusé
PAUSE = 1.0                # secondes entre deux requêtes vers le même site

MYMEMORY_BASE = os.environ.get("MYMEMORY_BASE", "https://api.mymemory.translated.net")
MYMEMORY_EMAIL = os.environ.get("MYMEMORY_EMAIL", "").strip()
# Plafond de caractères envoyés par passage : 50 000 par jour avec l'adresse e-mail, 5 000 sans.
PLAFOND_TRAD = 20_000 if MYMEMORY_EMAIL else 4_000

# Rubriques dans l'ordre d'affichage
RUBRIQUES = ["International", "France", "Angleterre", "Irlande", "Écosse", "Galles", "Afrique du Sud", "Argentine"]

# traduction : "aucune" (déjà en français), "titre" (traduction permise), "article" (titre intact,
# l'appli propose la traduction de l'article au lecteur)
SOURCES = [
    {"code": "figaro", "source": "Le Figaro", "site": "https://www.lefigaro.fr/sports/rugby",
     "rubrique": "France", "langue": "fr", "traduction": "aucune",
     "url": "https://www.lefigaro.fr/rss/figaro_rugby.xml"},
    {"code": "bbc", "source": "BBC Sport", "site": "https://www.bbc.co.uk/sport/rugby-union",
     "rubrique": "International", "langue": "en", "traduction": "article",
     "url": "https://feeds.bbci.co.uk/sport/rugby-union/rss.xml"},
    {"code": "bbc-ang", "source": "BBC Sport", "site": "https://www.bbc.co.uk/sport/rugby-union/english",
     "rubrique": "Angleterre", "langue": "en", "traduction": "article",
     "url": "https://feeds.bbci.co.uk/sport/rugby-union/english/rss.xml"},
    {"code": "bbc-irl", "source": "BBC Sport", "site": "https://www.bbc.co.uk/sport/rugby-union/irish",
     "rubrique": "Irlande", "langue": "en", "traduction": "article",
     "url": "https://feeds.bbci.co.uk/sport/rugby-union/irish/rss.xml"},
    {"code": "bbc-eco", "source": "BBC Sport", "site": "https://www.bbc.co.uk/sport/rugby-union/scottish",
     "rubrique": "Écosse", "langue": "en", "traduction": "article",
     "url": "https://feeds.bbci.co.uk/sport/rugby-union/scottish/rss.xml"},
    {"code": "bbc-gal", "source": "BBC Sport", "site": "https://www.bbc.co.uk/sport/rugby-union/welsh",
     "rubrique": "Galles", "langue": "en", "traduction": "article",
     "url": "https://feeds.bbci.co.uk/sport/rugby-union/welsh/rss.xml"},
    {"code": "rte", "source": "RTÉ", "site": "https://www.rte.ie/sport/rugby/",
     "rubrique": "Irlande", "langue": "en", "traduction": "titre",
     "url": "https://www.rte.ie/feeds/rss/?index=/sport/rugby/"},
    {"code": "sarm", "source": "SA Rugby Magazine", "site": "https://www.sarugbymag.co.za/",
     "rubrique": "Afrique du Sud", "langue": "en", "traduction": "article",
     "url": "https://www.sarugbymag.co.za/feed/"},
    {"code": "ole", "source": "Olé", "site": "https://www.ole.com.ar/rugby/",
     "rubrique": "Argentine", "langue": "es", "traduction": "article",
     "url": "https://www.ole.com.ar/rss/rugby/"},
]

NS_MEDIA = "{http://search.yahoo.com/mrss/}"
NS_ATOM = "{http://www.w3.org/2005/Atom}"


def sources():
    chemin = os.environ.get("ACTU_SOURCES")  # pour les essais locaux uniquement
    return C.lire_json(chemin, SOURCES) if chemin else SOURCES


# ---------------------------------------------------------------- réseau
def telecharger(url, accept="application/rss+xml, application/xml;q=0.9, */*;q=0.5"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=30) as r:
        donnees = r.read(TAILLE_MAX + 1)
        if len(donnees) > TAILLE_MAX:
            raise ValueError("flux trop volumineux")
        return r.status, donnees


_ROBOTS = {}


def robots_autorise(url):
    """True / False ; None si robots.txt est injoignable (on s'abstient alors de lire le flux)."""
    p = urllib.parse.urlsplit(url)
    hote = f"{p.scheme}://{p.netloc}"
    if hote not in _ROBOTS:
        rp = urllib.robotparser.RobotFileParser()
        try:
            _, corps = telecharger(hote + "/robots.txt", accept="text/plain, */*;q=0.5")
            rp.parse(corps.decode("utf-8", "replace").splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                rp.disallow_all = True
            elif 400 <= e.code < 500:
                rp.allow_all = True      # pas de robots.txt : aucune restriction déclarée
            else:
                rp = None
        except Exception:  # noqa: BLE001
            rp = None
        _ROBOTS[hote] = rp
        time.sleep(PAUSE)
    rp = _ROBOTS[hote]
    return None if rp is None else rp.can_fetch(UA, url)


# ---------------------------------------------------------------- lecture des flux
def analyseur():
    try:
        from defusedxml import ElementTree as ET  # protège contre les fichiers XML piégés
    except ImportError:  # pragma: no cover
        import xml.etree.ElementTree as ET
    return ET


def texte_propre(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def date_iso(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError, IndexError):
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def image_de(el):
    for tag in (NS_MEDIA + "thumbnail", NS_MEDIA + "content"):
        for m in el.iter(tag):
            url = m.get("url")
            if url and (tag.endswith("thumbnail") or (m.get("medium") or m.get("type") or "image").startswith("image")):
                return url
    for e in el.iter("enclosure"):
        if (e.get("type") or "").startswith("image") and e.get("url"):
            return e.get("url")
    return None


def lien_sur(url):
    try:
        p = urllib.parse.urlsplit((url or "").strip())
    except ValueError:
        return None
    return p.geturl() if p.scheme in ("http", "https") and p.netloc else None


def lire_flux(donnees):
    ET = analyseur()
    racine = ET.fromstring(donnees)
    articles = []
    items = list(racine.iter("item"))
    if items:  # RSS 2.0
        for it in items:
            articles.append({"titre": texte_propre(it.findtext("title")),
                             "lien": lien_sur(it.findtext("link") or it.findtext("guid")),
                             "date": date_iso(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date")),
                             "image": lien_sur(image_de(it))})
    else:  # Atom
        for en in racine.iter(NS_ATOM + "entry"):
            lien = None
            for l in en.findall(NS_ATOM + "link"):
                if l.get("rel", "alternate") == "alternate":
                    lien = l.get("href")
                    break
            articles.append({"titre": texte_propre(en.findtext(NS_ATOM + "title")),
                             "lien": lien_sur(lien),
                             "date": date_iso(en.findtext(NS_ATOM + "published") or en.findtext(NS_ATOM + "updated")),
                             "image": lien_sur(image_de(en))})
    return [a for a in articles if a["titre"] and a["lien"]]


def identifiant(lien):
    p = urllib.parse.urlsplit(lien)
    canon = f"{p.netloc.lower()}{p.path}" + (f"?{p.query}" if p.query and "id=" in p.query else "")
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- traduction (RTÉ seulement)
class Traducteur:
    def __init__(self, cache):
        self.cache, self.envoyes, self.arret, self.faites, self.echecs = cache, 0, None, 0, 0

    def traduire(self, texte, langue):
        cle = langue + "|" + texte
        if cle in self.cache:
            return self.cache[cle]
        if self.arret or self.envoyes + len(texte) > PLAFOND_TRAD:
            self.arret = self.arret or "plafond du passage atteint"
            return None
        params = {"q": texte, "langpair": f"{langue}|fr"}
        if MYMEMORY_EMAIL:
            params["de"] = MYMEMORY_EMAIL
        url = MYMEMORY_BASE + "/get?" + urllib.parse.urlencode(params)
        self.envoyes += len(texte)
        try:
            _, corps = telecharger(url, accept="application/json")
            rep = json.loads(corps.decode("utf-8"))
        except Exception as e:  # noqa: BLE001 ; jamais l'adresse dans le journal
            self.echecs += 1
            self.arret = "service injoignable (" + type(e).__name__ + ")"
            return None
        trad = html.unescape(((rep.get("responseData") or {}).get("translatedText") or "")).strip()
        statut = str(rep.get("responseStatus"))
        if statut != "200" or not trad or "MYMEMORY WARNING" in trad.upper():
            self.echecs += 1
            self.arret = f"refus du service (statut {statut})"
            return None
        self.cache[cle] = trad
        self.faites += 1
        time.sleep(0.5)
        return trad


# ---------------------------------------------------------------- principal
def lien_traduction(lien, langue):
    return "https://translate.google.com/translate?" + urllib.parse.urlencode(
        {"sl": langue, "tl": "fr", "hl": "fr", "u": lien})


def main():
    maintenant = datetime.now(timezone.utc)
    jour = maintenant.strftime("%Y-%m-%d")
    lignes = []
    def info(t):  # noqa: E306
        lignes.append(f"{time.time() - C.J.t0:6.1f}s  {t}")
        print(lignes[-1], flush=True)

    if not C.CODE:
        print("CODE_TML absent : rien n'est lu ni écrit (les actualités ne s'écrivent jamais en clair).")
        return 1
    auto = os.environ.get("GITHUB_EVENT_NAME") == "schedule"
    if auto and (C.lire_texte(DERNIERE) or "").strip() == jour:
        print("Actualités déjà collectées aujourd'hui : rien à faire.")
        return 0

    sel = C.sel_commun()
    base = C.lire_chiffre(FICHIER, {"articles": [], "traductions": {}})   # exception si mauvais code
    anciens = {a["id"]: a for a in base.get("articles", [])}
    trad = Traducteur(base.get("traductions", {}))
    limite = (maintenant - timedelta(days=DUREE_JOURS)).strftime("%Y-%m-%dT%H:%MZ")
    bilan, articles = [], dict(anciens)

    for s in sources():
        b = {"code": s["code"], "source": s["source"], "rubrique": s["rubrique"], "etat": "?", "lus": 0, "nouveaux": 0}
        bilan.append(b)
        ok = robots_autorise(s["url"])
        if ok is not True:
            b["etat"] = "interdit par robots.txt" if ok is False else "robots.txt injoignable : flux non lu"
            info(f"{s['code']} : {b['etat']}")
            continue
        try:
            _, corps = telecharger(s["url"])
            lus = lire_flux(corps)
        except Exception as e:  # noqa: BLE001
            b["etat"] = "échec : " + type(e).__name__ + (f" {e.code}" if isinstance(e, urllib.error.HTTPError) else "")
            info(f"{s['code']} : {b['etat']}")
            time.sleep(PAUSE)
            continue
        b["etat"], b["lus"] = "OK", len(lus)
        for a in lus:
            i = identifiant(a["lien"])
            if i in articles:
                art = articles[i]
                if s["rubrique"] not in art["rubriques"]:
                    art["rubriques"].append(s["rubrique"])
                continue
            date = a["date"] or maintenant.strftime("%Y-%m-%dT%H:%MZ")
            if date < limite:
                continue
            art = {"id": i, "titre": a["titre"], "langue": s["langue"], "date": date, "lien": a["lien"],
                   "image": a["image"], "source": s["source"], "site": s["site"], "code_source": s["code"],
                   "rubriques": [s["rubrique"]], "traduction": s["traduction"], "vu_le": jour}
            if s["traduction"] == "titre":
                art["titre_fr"] = trad.traduire(a["titre"], s["langue"])
            if s["traduction"] in ("titre", "article"):
                art["lien_traduction"] = lien_traduction(a["lien"], s["langue"])
            articles[i] = art
            b["nouveaux"] += 1
        info(f"{s['code']} : {b['lus']} articles lus, {b['nouveaux']} nouveaux")
        time.sleep(PAUSE)

    # Rattrapage des traductions manquantes (service indisponible lors d'un passage précédent)
    for art in articles.values():
        if art["traduction"] == "titre" and not art.get("titre_fr") and not trad.arret:
            art["titre_fr"] = trad.traduire(art["titre"], art["langue"])

    # Durée de conservation et plafond par source
    garder, par_source = [], {}
    for art in sorted(articles.values(), key=lambda a: a["date"], reverse=True):
        if art["date"] < limite:
            continue
        n = par_source.get(art["code_source"], 0)
        if n >= MAX_PAR_SOURCE:
            continue
        par_source[art["code_source"]] = n + 1
        garder.append(art)
    utiles = {art["langue"] + "|" + art["titre"] for art in garder if art.get("titre_fr")}
    traductions = {k: v for k, v in trad.cache.items() if k in utiles}

    contenu = {"version": VERSION, "mise_a_jour": maintenant.strftime("%Y-%m-%dT%H:%MZ"),
               "rubriques": RUBRIQUES,
               "sources": [{k: s[k] for k in ("code", "source", "site", "rubrique", "langue", "traduction")}
                           for s in sources()],
               "articles": garder, "traductions": traductions}
    empreintes = C.lire_json(os.path.join(C.ETAT, "empreintes.json"), {}) or {}
    _, change = C.ecrire_chiffre_si_change(FICHIER, contenu, sel, empreintes)
    C.ecrire_json(os.path.join(C.ETAT, "empreintes.json"), empreintes)
    C.ecrire_texte(DERNIERE, jour + "\n")

    sans_trad = sum(1 for a in garder if a["traduction"] == "titre" and not a.get("titre_fr"))
    echecs = [b for b in bilan if b["etat"] != "OK"]
    r = ["# Rapport des actualités H2H Rugby", "",
         f"- Date : {maintenant.strftime('%d/%m/%Y %H:%M')} UTC",
         f"- Version : {VERSION}",
         f"- État : **{'OK' if not echecs else 'OK avec ' + str(len(echecs)) + ' flux en échec'}**",
         f"- Articles gardés : {len(garder)} (durée {DUREE_JOURS} jours, {MAX_PAR_SOURCE} au plus par flux) ; fichier "
         + ("mis à jour" if change else "inchangé"),
         f"- Traductions (RTÉ) : {trad.faites} faites ce passage, {sans_trad} titres en attente"
         + (f" ; arrêt : {trad.arret}" if trad.arret else "")
         + ("" if MYMEMORY_EMAIL else " ; adresse MyMemory absente (quota réduit)"),
         "", "Aucun titre n'est écrit dans ce rapport : le dépôt est public.", "",
         "| Flux | Source | Rubrique | État | Lus | Nouveaux | Gardés |", "|---|---|---|---|---|---|---|"]
    r += [f"| {b['code']} | {b['source']} | {b['rubrique']} | {b['etat']} | {b['lus']} | {b['nouveaux']} | "
          f"{par_source.get(b['code'], 0)} |" for b in bilan]
    r += ["", "## Déroulement", "", "```"] + lignes + ["```", ""]
    C.ecrire_texte(RAPPORT, "\n".join(r))
    return 0 if len(echecs) < len(bilan) else 1


if __name__ == "__main__":
    sys.exit(main())
