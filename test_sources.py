#!/usr/bin/env python3
"""Test des sources « actualités » et « joueurs » pour H2H Rugby.

Version 1.0 du 22/12/2026. Bibliothèque standard uniquement. Lancement à la main.
A. Flux RSS candidats : réponse, nombre d'articles, date du dernier, langue, exemples, images, robots.txt.
B. Highlightly : fiche détaillée d'un match (compositions ?). 5 requêtes au plus, rien sous 20 restantes.
Compte rendu : rapport/test-sources.md (titres d'exemple seulement, aucun texte d'article).
"""
import email.utils
import gzip
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

UA = "h2h-rugby-test/1.0 (+https://github.com/denzelkurt-maker/h2h-rugby)"
SORTIE = os.path.join("rapport", "test-sources.md")

# (zone, source, [adresses candidates]) : la première qui répond est gardée
FLUX = [
    ("France", "L'Équipe", ["https://dwh.lequipe.fr/api/edito/rss?path=/Rugby/"]),
    ("France", "Rugbyrama", ["https://www.rugbyrama.fr/rss.xml", "https://www.rugbyrama.fr/rss"]),
    ("France", "Le Rugbynistère", ["https://www.lerugbynistere.fr/feed", "https://www.lerugbynistere.fr/rss"]),
    ("France", "RMC Sport", ["https://rmcsport.bfmtv.com/rss/rugby/"]),
    ("France", "franceinfo", ["https://www.francetvinfo.fr/sports/rugby.rss"]),
    ("France", "20 Minutes", ["https://www.20minutes.fr/feeds/rss-rugby.xml"]),
    ("France", "Eurosport", ["https://www.eurosport.fr/rugby/rss.xml"]),
    ("France", "Le Figaro", ["https://www.lefigaro.fr/rss/figaro_rugby.xml"]),
    ("France", "Ouest-France", ["https://www.ouest-france.fr/rss/sport/rugby", "https://www.ouest-france.fr/rss-en-continu.xml?sport=rugby"]),
    ("France", "Sud Ouest", ["https://www.sudouest.fr/sport/rugby/rss.xml", "https://www.sudouest.fr/rss/sport/rugby.xml"]),
    ("Angleterre", "BBC Sport (anglais)", ["https://feeds.bbci.co.uk/sport/rugby-union/english/rss.xml"]),
    ("Monde", "BBC Sport (rugby à XV)", ["https://feeds.bbci.co.uk/sport/rugby-union/rss.xml"]),
    ("Angleterre", "The Guardian", ["https://www.theguardian.com/sport/rugby-union/rss"]),
    ("Angleterre", "The Independent", ["https://www.independent.co.uk/sport/rugby/rugby-union/rss"]),
    ("Monde", "RugbyPass", ["https://www.rugbypass.com/feed/", "https://www.rugbypass.com/news/feed/"]),
    ("Monde", "Planet Rugby", ["https://www.planetrugby.com/feed", "https://www.planetrugby.com/feed/"]),
    ("Monde", "World Rugby", ["https://www.world.rugby/news/rss", "https://www.world.rugby/rss"]),
    ("Irlande", "RTÉ", ["https://www.rte.ie/feeds/rss/?index=/sport/rugby/"]),
    ("Irlande", "BBC Sport (irlandais)", ["https://feeds.bbci.co.uk/sport/rugby-union/irish/rss.xml"]),
    ("Irlande", "Irish Examiner", ["https://www.irishexaminer.com/feeds/rss/sport/rugby", "https://www.irishexaminer.com/rss/sport/rugby"]),
    ("Écosse", "BBC Sport (écossais)", ["https://feeds.bbci.co.uk/sport/rugby-union/scottish/rss.xml"]),
    ("Galles", "BBC Sport (gallois)", ["https://feeds.bbci.co.uk/sport/rugby-union/welsh/rss.xml"]),
    ("Galles", "WalesOnline", ["https://www.walesonline.co.uk/sport/rugby/?service=rss"]),
    ("Italie", "OnRugby", ["https://www.onrugby.it/feed/"]),
    ("Nouvelle-Zélande", "RNZ (sport)", ["https://www.rnz.co.nz/rss/sport.xml"]),
    ("Nouvelle-Zélande", "NZ Herald", ["https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/sport/rugby/?outputType=xml"]),
    ("Nouvelle-Zélande", "Stuff", ["https://www.stuff.co.nz/rss/sport/rugby", "https://www.stuff.co.nz/sport/rugby/rss"]),
    ("Afrique du Sud", "News24", ["https://feeds.24.com/articles/sport/rugby/rss", "https://feeds.news24.com/articles/sport/rugby/rss"]),
    ("Afrique du Sud", "SA Rugby Magazine", ["https://www.sarugbymag.co.za/feed/"]),
    ("Australie", "Sydney Morning Herald", ["https://www.smh.com.au/rss/sport/rugby-union.xml"]),
    ("Australie", "ABC (sport)", ["https://www.abc.net.au/news/feed/2942460/rss.xml", "https://www.abc.net.au/sport/feed/2942460/rss.xml"]),
    ("Argentine", "Olé", ["https://www.ole.com.ar/rss/rugby/"]),
    ("Argentine", "La Nación", ["https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/deportes/rugby/?outputType=xml"]),
    ("Japon", "The Japan Times", ["https://www.japantimes.co.jp/sports/rugby/feed/", "https://www.japantimes.co.jp/feed/topstories/"]),
    ("Fidji", "FBC News", ["https://www.fbcnews.com.fj/sports/feed/", "https://www.fbcnews.com.fj/feed/"]),
    ("Fidji", "The Fiji Times", ["https://www.fijitimes.com.fj/category/sports/feed/", "https://www.fijitimes.com.fj/feed/"]),
]
NS_MEDIA = "{http://search.yahoo.com/mrss/}"
MOTS_RUGBY = re.compile(r"(?i)rugby|top 14|pro d2|premiership|urc|six nations|6 nations|all blacks|springboks|"
                        r"wallabies|pumas|xv de france|champions cup|super rugby|test match|essai|try\b")


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip",
                                               "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        corps = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or corps[:2] == b"\x1f\x8b":
            corps = gzip.decompress(corps)
        return r.status, r.geturl(), corps


def robots_ok(url):
    p = urllib.parse.urlparse(url)
    rp = urllib.robotparser.RobotFileParser()
    try:
        _, _, corps = get(f"{p.scheme}://{p.netloc}/robots.txt", timeout=15)
        rp.parse(corps.decode("utf-8", "replace").splitlines())
    except Exception:
        return "robots.txt absent ou illisible"
    chemin = p.path + ("?" + p.query if p.query else "")
    return "autorisé" if rp.can_fetch(UA, chemin) and rp.can_fetch("*", chemin) else "**INTERDIT par robots.txt**"


def lire_flux(corps):
    racine = ET.fromstring(corps)
    items = list(racine.iter("item")) or list(racine.iter("{http://www.w3.org/2005/Atom}entry"))
    lang = (racine.findtext("channel/language") or racine.get("{http://www.w3.org/XML/1998/namespace}lang") or "?")
    res = []
    for it in items:
        titre = (it.findtext("title") or it.findtext("{http://www.w3.org/2005/Atom}title") or "").strip()
        d = it.findtext("pubDate") or it.findtext("{http://www.w3.org/2005/Atom}updated") or ""
        try:
            quand = email.utils.parsedate_to_datetime(d).astimezone(timezone.utc)
        except (TypeError, ValueError):
            try:
                quand = datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(timezone.utc)
            except ValueError:
                quand = None
        image = any(True for _ in it.iter(NS_MEDIA + "content")) or any(True for _ in it.iter(NS_MEDIA + "thumbnail")) \
            or any((e.get("type") or "").startswith("image") for e in it.iter("enclosure")) \
            or "<img" in (it.findtext("description") or "")
        res.append((titre, quand, image))
    return lang, res


def tester_flux():
    lignes = ["| Zone | Source | État | Articles | Dernier article (UTC) | Rugby* | Images | Langue | robots.txt | Adresse retenue |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    exemples = []
    for zone, source, adresses in FLUX:
        ok, erreurs = None, []
        for url in adresses:
            try:
                statut, finale, corps = get(url)
                lang, items = lire_flux(corps)
                ok = (url, finale, lang, items)
                break
            except Exception as e:
                erreurs.append(f"{type(e).__name__} {str(e)[:60]}")
        if not ok:
            lignes.append(f"| {zone} | {source} | ÉCHEC : {' ; '.join(erreurs)} | | | | | | | |")
            continue
        url, finale, lang, items = ok
        dates = [q for _, q, _ in items if q]
        dernier = max(dates).strftime("%d/%m/%Y %H:%M") if dates else "?"
        rugby = sum(1 for t, _, _ in items if MOTS_RUGBY.search(t))
        img = sum(1 for _, _, i in items if i)
        lignes.append(f"| {zone} | {source} | OK | {len(items)} | {dernier} | {rugby} | {img} | {lang} | "
                      f"{robots_ok(finale)} | `{url}` |")
        exemples.append(f"- **{source}** : " + " · ".join(f"« {t[:90]} »" for t, _, _ in items[:3]))
        time.sleep(1)
    return lignes, exemples


def tester_highlightly():
    cle = os.environ.get("HIGHLIGHTLY_KEY", "").strip()
    out = []
    if not cle:
        return ["Secret `HIGHLIGHTLY_KEY` absent : partie sautée."]
    appels = [0]
    restant = [None]

    def hl(chemin, params=None):
        if appels[0] >= 5 or (restant[0] is not None and restant[0] < 20):
            out.append(f"- SAUTÉ (plafond ou quota) : `{chemin}`")
            return None
        url = "https://rugby.highlightly.net" + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
        req = urllib.request.Request(url, headers={"x-rapidapi-key": cle, "User-Agent": UA})
        appels[0] += 1
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                statut, ent, corps = r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            statut, ent, corps = e.code, e.headers, e.read()
        rest = ent.get("x-ratelimit-requests-remaining") if ent else None
        if rest and rest.isdigit():
            restant[0] = int(rest)
        out.append(f"- `{chemin}` {params or ''} : HTTP {statut}, quota restant {rest}")
        return json.loads(corps) if statut == 200 else None

    def structure(o, pre="", prof=0):
        r = []
        if isinstance(o, dict) and prof < 4:
            for k, v in o.items():
                r.append(pre + k + (f" [{len(v)}]" if isinstance(v, list) else ""))
                if isinstance(v, dict):
                    r += structure(v, pre + k + ".", prof + 1)
                elif isinstance(v, list) and v and isinstance(v[0], dict):
                    r += structure(v[0], pre + k + "[].", prof + 1)
        return r

    for nom, lid, dates in (("Top 14", 14400, ["2026-12-20", "2026-12-21"]), ("Pro D2", 15251, ["2026-12-18", "2026-12-19"])):
        mid = None
        for d in dates:
            rep = hl("/matches", {"leagueId": lid, "date": d, "limit": 5})
            for m in (rep or {}).get("data") or []:
                if "finish" in str((m.get("state") or {}).get("description", "")).lower():
                    mid = m.get("id")
                    break
            if mid or rep is None:
                break
        if not mid:
            out.append(f"- {nom} : aucun match terminé trouvé")
            continue
        det = hl(f"/matches/{mid}")
        if not det:
            continue
        obj = det[0] if isinstance(det, list) and det else det
        txt = json.dumps(obj, ensure_ascii=False).lower()
        out.append(f"- **{nom}, match {mid}** : compositions « lineup » présent : {'oui' if 'lineup' in txt else 'non'} ; "
                   f"« player » : {'oui' if 'player' in txt else 'non'} ; « events » : {'oui' if 'event' in txt else 'non'} ; "
                   f"« statistics » : {'oui' if 'statistic' in txt else 'non'}")
        out.append("  - champs : `" + "`, `".join(structure(obj)[:80]) + "`")
    out.append(f"\n{appels[0]} requêtes Highlightly.")
    return out


def main():
    debut = datetime.now(timezone.utc)
    lignes, exemples = tester_flux()
    hl = tester_highlightly()
    r = ["# Test des sources actualités et joueurs", "",
         f"Script 1.0 · {debut.strftime('%d/%m/%Y %H:%M')} UTC · fichier à supprimer après lecture.", "",
         "## A. Flux d'actualités", "",
         "*Rugby : nombre de titres contenant un mot du rugby (utile pour les flux généralistes).", ""] + lignes + \
        ["", "### Exemples de titres (3 premiers)", ""] + exemples + ["", "## B. Highlightly : fiche d'un match", ""] + hl
    os.makedirs("rapport", exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write("\n".join(r) + "\n")
    print("\n".join(r))


if __name__ == "__main__":
    main()
