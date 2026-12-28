# H2H Rugby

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
