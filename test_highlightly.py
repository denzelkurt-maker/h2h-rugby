#!/usr/bin/env python3
"""Test Highlightly Rugby API (offre gratuite) pour H2H Rugby.

Version 1.0 du 21/12/2026. Bibliotheque standard uniquement.
Plafond dur : 14 requetes. Arret si le quota restant passe sous 5.
La cle est lue dans la variable HIGHLIGHTLY_KEY (secret GitHub), jamais ecrite.
Compte rendu : rapport/test-highlightly.md
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "https://rugby.highlightly.net"
CLE = os.environ.get("HIGHLIGHTLY_KEY", "").strip()
PLAFOND = 14
DATE_TEST = "2026-12-20"
SORTIE = os.path.join("rapport", "test-highlightly.md")
UA = "h2h-rugby-test/1.0 (+https://github.com/denzelkurt-maker/h2h-rugby)"

CIBLES = [
    ("Top 14", ["top 14"]),
    ("Pro D2", ["pro d2"]),
    ("Premiership", ["premiership"]),
    ("URC", ["united rugby championship", "urc"]),
    ("Champions Cup", ["champions cup"]),
    ("Challenge Cup", ["challenge cup"]),
    ("Six Nations", ["six nations", "6 nations"]),
    ("Rugby Championship", ["rugby championship"]),
    ("Nations Championship", ["nations championship"]),
    ("Super Rugby Pacific", ["super rugby"]),
    ("Coupe du monde", ["world cup"]),
    ("Japan League One", ["league one"]),
    ("Pacific Nations Cup", ["pacific nations"]),
    ("Super Rugby Americas", ["americas"]),
]

journal = []   # lignes de deroulement
appels = 0
restant = None


def appel(chemin, params=None):
    """GET sur l'API ; renvoie le JSON ou None. Respecte le plafond."""
    global appels, restant
    if appels >= PLAFOND:
        journal.append(f"- SAUTE (plafond {PLAFOND} atteint) : `{chemin}` {params or ''}")
        return None
    if restant is not None and restant < 5:
        journal.append(f"- SAUTE (quota restant {restant}) : `{chemin}` {params or ''}")
        return None
    url = BASE + chemin
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"x-rapidapi-key": CLE, "User-Agent": UA, "Accept": "application/json"})
    appels += 1
    t0 = time.time()
    statut, entetes, corps = None, {}, b""
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            statut, entetes, corps = r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        statut, entetes, corps = e.code, dict(e.headers or {}), e.read()
    except Exception as e:  # reseau
        journal.append(f"- {appels}. `{chemin}` {params or ''} : ERREUR {type(e).__name__} {e}")
        return None
    duree = time.time() - t0
    low = {k.lower(): v for k, v in entetes.items()}
    lim = low.get("x-ratelimit-requests-limit")
    rest = low.get("x-ratelimit-requests-remaining")
    if rest is not None:
        try:
            restant = int(rest)
        except ValueError:
            pass
    journal.append(f"- {appels}. `{chemin}` {params or ''} : HTTP {statut}, {len(corps)} octets, {duree:.1f} s, quota {rest}/{lim}")
    if statut != 200:
        journal.append(f"  - corps : `{corps[:300].decode('utf-8', 'replace')}`")
        return None
    try:
        return json.loads(corps)
    except ValueError:
        journal.append("  - reponse non JSON")
        return None


def donnees(rep):
    if isinstance(rep, dict) and "data" in rep:
        return rep["data"] or []
    if isinstance(rep, list):
        return rep
    return []


def cles(obj, prefixe="", prof=0):
    """Liste des champs (avec sous-champs) d'un objet, pour decrire la structure."""
    out = []
    if isinstance(obj, dict) and prof < 3:
        for k, v in obj.items():
            out.append(prefixe + k)
            if isinstance(v, dict):
                out += cles(v, prefixe + k + ".", prof + 1)
            elif isinstance(v, list) and v and isinstance(v[0], dict):
                out += cles(v[0], prefixe + k + "[].", prof + 1)
    return out


def extrait(obj, n=1500):
    return json.dumps(obj, ensure_ascii=False, indent=1)[:n]


def nom_ligue(l):
    return str(l.get("name") or l.get("leagueName") or "")


def main():
    if not CLE:
        print("Secret HIGHLIGHTLY_KEY absent : rien n'est appele.")
        os.makedirs("rapport", exist_ok=True)
        with open(SORTIE, "w", encoding="utf-8") as f:
            f.write("# Test Highlightly\n\nSecret `HIGHLIGHTLY_KEY` absent ou vide : aucun appel.\n")
        return 0

    r = []  # sections du rapport
    # 1. Ligues (pagination, 3 pages au plus)
    ligues, offset, total = [], 0, None
    for _ in range(3):
        rep = appel("/leagues", {"limit": 100, "offset": offset})
        lot = donnees(rep)
        ligues += lot
        pag = rep.get("pagination", {}) if isinstance(rep, dict) else {}
        total = pag.get("totalCount", total)
        if not lot or total is None or len(ligues) >= int(total):
            break
        offset += 100
    r.append(f"## 1. Ligues visibles avec l'offre gratuite\n\n{len(ligues)} ligues lues (total annoncé : {total}).\n")
    if ligues:
        r.append("Champs d'une ligue : `" + "`, `".join(cles(ligues[0])) + "`\n")
    trouves = {}
    r.append("| Cible | Ligue trouvée (id, pays) |\n|---|---|")
    for cible, motifs in CIBLES:
        hits = [l for l in ligues if any(m in nom_ligue(l).lower() for m in motifs)]
        if cible == "Super Rugby Pacific":
            hits = [l for l in hits if "america" not in nom_ligue(l).lower()]
        if cible == "Rugby Championship":
            hits = [l for l in hits if "united" not in nom_ligue(l).lower()]
        if hits:
            trouves[cible] = hits[0]
        txt = " ; ".join(f"{nom_ligue(l)} (id {l.get('id')}, {(l.get('country') or {}).get('name', '?') if isinstance(l.get('country'), dict) else l.get('country', '?')})" for l in hits[:4]) or "**absente**"
        r.append(f"| {cible} | {txt} |")
    r.append("\n<details><summary>Toutes les ligues</summary>\n")
    for l in ligues:
        c = l.get("country")
        pays = c.get("name") if isinstance(c, dict) else c
        r.append(f"- {l.get('id')} · {nom_ligue(l)} · {pays}")
    r.append("\n</details>\n")

    # 2. Matchs d'une journee
    rep = appel("/matches", {"date": DATE_TEST, "limit": 100})
    ms = donnees(rep)
    pag = rep.get("pagination", {}) if isinstance(rep, dict) else {}
    r.append(f"## 2. Matchs du {DATE_TEST}\n\n{len(ms)} matchs lus (total annoncé : {pag.get('totalCount')}).\n")
    if ms:
        r.append("Champs d'un match : `" + "`, `".join(cles(ms[0])) + "`\n")
        par_ligue = {}
        for m in ms:
            lg = m.get("league") or {}
            par_ligue[nom_ligue(lg) if isinstance(lg, dict) else str(lg)] = par_ligue.get(nom_ligue(lg) if isinstance(lg, dict) else str(lg), 0) + 1
        r.append("Par ligue : " + ", ".join(f"{k} ({v})" for k, v in sorted(par_ligue.items())) + "\n")
        ex = next((m for m in ms if "top 14" in nom_ligue(m.get("league") or {}).lower()), ms[0])
        r.append("Exemple :\n\n```json\n" + extrait(ex) + "\n```\n")

    # 3. Saisons, classements, profondeur : Top 14 et Pro D2
    for cible in ("Top 14", "Pro D2"):
        lg = trouves.get(cible)
        r.append(f"## 3. {cible}\n")
        if not lg:
            r.append("Ligue absente de la liste : rien d'autre n'est demandé.\n")
            continue
        det = appel(f"/leagues/{lg.get('id')}")
        det_l = donnees(det)
        det_o = det_l[0] if det_l else (det if isinstance(det, dict) else {})
        saisons = det_o.get("seasons") or []
        vals = []
        for s in saisons:
            v = s.get("season") if isinstance(s, dict) else s
            if v is not None:
                vals.append(v)
        r.append(f"Saisons annoncées : {vals if vals else 'non indiquées'}\n")
        if not vals:
            r.append("Détail de la ligue :\n\n```json\n" + extrait(det_o, 800) + "\n```\n")
        derniere = max(vals) if vals else 2026
        st = appel("/standings", {"leagueId": lg.get("id"), "season": derniere})
        r.append(f"Classement, saison {derniere} :\n")
        if st:
            txt = json.dumps(st, ensure_ascii=False)
            r.append(f"- champ contenant « bonus » : {'oui' if 'bonus' in txt.lower() else 'non'}")
            r.append(f"- structure : `" + "`, `".join(cles(st if isinstance(st, dict) else {'data': st})) + "`")
            r.append("\n```json\n" + extrait(st, 2500) + "\n```\n")
        else:
            r.append("- aucune donnée (voir le déroulement)\n")
        if cible == "Top 14" and vals:
            plus_ancienne = min(vals)
            h = appel("/matches", {"leagueId": lg.get("id"), "season": plus_ancienne, "limit": 5})
            hp = h.get("pagination", {}) if isinstance(h, dict) else {}
            r.append(f"Profondeur : saison la plus ancienne {plus_ancienne}, {hp.get('totalCount', len(donnees(h)))} matchs annoncés.\n")

    # 4. Nations Championship 2026
    nc = trouves.get("Nations Championship")
    r.append("## 4. Nations Championship 2026\n")
    if nc:
        h = appel("/matches", {"leagueId": nc.get("id"), "season": 2026, "limit": 100})
        hm = donnees(h)
        r.append(f"{len(hm)} matchs lus ; avec score : {sum(1 for m in hm if 'score' in json.dumps(m).lower())} (indicatif).\n")
        if hm:
            r.append("```json\n" + extrait(hm[-1], 1200) + "\n```\n")
    else:
        r.append("Ligue absente de la liste.\n")

    entete = [
        "# Test Highlightly Rugby (offre gratuite)",
        "",
        f"Script 1.0 · exécuté le {datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M')} UTC · {appels} requêtes sur {PLAFOND} autorisées · quota restant : {restant}",
        "",
        "Extraits limités à quelques lignes, pour vérifier la structure. Fichier à supprimer après lecture.",
        "",
        "## Déroulement",
        "",
    ]
    os.makedirs("rapport", exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write("\n".join(entete + journal + [""] + r) + "\n")
    print("\n".join(journal))
    print(f"{appels} requetes. Rapport : {SORTIE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
