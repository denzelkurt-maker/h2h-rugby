# Rapport de collecte H2H Rugby

- Date : 22/12/2026 12:58 UTC, durée 23 s
- Version du collecteur : 1.0.2 du 21/12/2026
- État : **OK**
- Highlightly : 79 requêtes, quota restant 17 sur 100, arrêt : plafond de 80 requêtes par passage atteint
- rugby-data : inchangé (14796 matchs dans le périmètre)

## Matchs par compétition

| Compétition | Matchs | dont Highlightly | dont rugby-data seul | Première date | Dernière date terminée | Historique Highlightly (saisons faites / disponibles) |
|---|---|---|---|---|---|---|
| Top 14 | 2827 | 1225 | 1602 | 2011-08-26 | 2026-12-20 | 7 / 7 |
| Pro D2 | 1610 | 1610 | 0 | 2020-09-03 | 2026-12-18 | 7 / 7 |
| Premiership | 846 | 768 | 78 | 2019-10-18 | 2026-12-20 | 7 / 7 |
| URC (ex-Celtic League, Pro12, Pro14) | 3029 | 924 | 2105 | 2001-08-17 | 2026-12-19 | 7 / 7 |
| Champions Cup | 470 | 400 | 70 | 2019-11-15 | 2026-12-13 | 7 / 7 |
| Challenge Cup | 374 | 310 | 64 | 2019-11-15 | 2026-12-13 | 7 / 7 |
| Six Nations (ex-Home Nations, Five Nations) | 1327 | 30 | 1297 | 1871-03-27 | 2026-03-14 | 2 / 6 |
| Rugby Championship (ex-Tri-Nations) | 200 | 0 | 200 | 1996-07-06 | 2020-12-05 | 0 / 6 |
| Nations Championship | 0 | 0 | 0 | - | - | 0 / 1 |
| Super Rugby | 2101 | 0 | 2101 | 1996-05-18 | 2026-05-30 | 0 / 6 |
| Coupe du monde | 429 | 0 | 429 | 1987-05-22 | 2023-10-28 | 0 / 2 |
| Tests internationaux | 1947 | 0 | 1947 | 1891-07-30 | 2025-11-29 | 0 / 14 |
| Pacific Nations Cup | 0 | 0 | 0 | - | - | 0 / 5 |
| Japan League One (ex-Top League) | 18 | 12 | 6 | 2026-05-23 | 2026-12-20 | 0 / 6 |
| Super Rugby Américas (ex-Súper Liga Americana) | 0 | 0 | 0 | - | - | 0 / 6 |

## Contrôles

- ecarts_de_score : 11
- hl_classements_lus : 19
- hl_matchs_par_date : 30
- hl_saisons_rattrapees : 30
- matchs_score_incertain : 11
- noms_appris : 73
- rd_non_retrouve_chez_hl : 400
- rd_rattache_a_hl : 4492
- rd_seul : 9885
- score_complete_par_rugby_data : 14
- scores_corriges_par_source_officielle : 8
- états de match inconnus : « Awarded » (19)
- saison Highlightly différente de la convention de date : aucune

## Scores départagés par une source officielle vérifiée (8)

Fichier `etat/corrections-scores.json`. Le score officiel n'est appliqué que s'il est celui de l'une des deux sources.


## Écarts de score entre les sources (11)

Ces matchs sont marqués « score incertain » et exclus des statistiques ; rien n'est tranché.

- URC (ex-Celtic League, Pro12, Pro14) 2025-01-25 Lions - Bulls : Highlightly 22-37, rugby-data 22-35
- URC (ex-Celtic League, Pro12, Pro14) 2025-05-31 Sharks - Munster Rugby : Highlightly 25-24, rugby-data 24-24
- URC (ex-Celtic League, Pro12, Pro14) 2026-03-28 Lions - Dragons RFC : Highlightly 42-5, rugby-data 42-26
- Challenge Cup 2026-10-17 Lyon - Sharks : Highlightly 33-33, rugby-data 33-40
- Challenge Cup 2026-12-12 Benetton Rugby - Lyon : Highlightly 36-19, rugby-data 43-19
- Challenge Cup 2026-12-13 Cheetahs - Dragons RFC : Highlightly 19-29, rugby-data 26-29
- Champions Cup 2022-05-07 Munster Rugby - Toulouse : Highlightly 24-25, rugby-data 24-24
- Champions Cup 2026-01-17 Toulouse - Sale Sharks : Highlightly 75-7, rugby-data 77-7
- Champions Cup 2026-10-17 Sale Sharks - Glasgow Warriors : Highlightly 27-45, rugby-data 27-47
- Champions Cup 2026-12-13 Racing 92 - Gloucester Rugby : Highlightly 52-22, rugby-data 52-24
- Premiership 2026-01-24 Harlequins - Leicester Tigers : Highlightly 7-36, rugby-data 7-34

## Matchs rugby-data non retrouvés chez Highlightly (400)

Saisons entièrement lues chez Highlightly : ces matchs ne sont pas ajoutés (risque de doublon).

- Champions Cup 2020-21 : 7
- Challenge Cup 2020-21 : 7
- Challenge Cup 2021-22 : 2
- Challenge Cup 2024-25 : 1
- Challenge Cup 2025-26 : 3
- Challenge Cup 2026-27 : 4
- Premiership 2020-21 : 57
- Premiership 2025-26 : 15
- Premiership 2026-27 : 53
- Pro D2 2026-27 : 64
- Top 14 2026-27 : 84
- URC (ex-Celtic League, Pro12, Pro14) 2020-21 : 31
- URC (ex-Celtic League, Pro12, Pro14) 2026-27 : 72

Exemples :

- URC (ex-Celtic League, Pro12, Pro14) 2020-08-21 Benetton Rugby - Zebre Parma (13-17)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-22 Scarlets - Cardiff Rugby (32-12)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-22 Glasgow Warriors - Edinburgh Rugby (15-30)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-22 Leinster Rugby - Munster Rugby (27-25)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-23 Ospreys - Dragons RFC (20-20)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-23 Connacht Rugby - Ulster Rugby (26-20)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-28 Edinburgh Rugby - Glasgow Warriors (3-15)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-29 Dragons RFC - Scarlets (20-41)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-29 Ulster Rugby - Leinster Rugby (10-28)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-30 Munster Rugby - Connacht Rugby (49-12)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-30 Cardiff Rugby - Ospreys (29-20)
- URC (ex-Celtic League, Pro12, Pro14) 2020-08-30 Zebre Parma - Benetton Rugby (9-16)
- URC (ex-Celtic League, Pro12, Pro14) 2020-09-04 Leinster Rugby - Munster Rugby (13-3)
- URC (ex-Celtic League, Pro12, Pro14) 2020-09-05 Edinburgh Rugby - Ulster Rugby (19-22)
- URC (ex-Celtic League, Pro12, Pro14) 2020-09-12 Leinster Rugby - Ulster Rugby (27-5)
- URC (ex-Celtic League, Pro12, Pro14) 2020-10-02 Zebre Parma - Cardiff Rugby (6-16)
- URC (ex-Celtic League, Pro12, Pro14) 2020-10-10 Cardiff Rugby - Connacht Rugby (29-7)
- URC (ex-Celtic League, Pro12, Pro14) 2020-10-26 Munster Rugby - Cardiff Rugby (38-27)
- URC (ex-Celtic League, Pro12, Pro14) 2020-11-02 Cardiff Rugby - Ulster Rugby (7-11)
- URC (ex-Celtic League, Pro12, Pro14) 2020-11-09 Edinburgh Rugby - Cardiff Rugby (18-0)
- URC (ex-Celtic League, Pro12, Pro14) 2020-11-16 Cardiff Rugby - Benetton Rugby (22-5)
- URC (ex-Celtic League, Pro12, Pro14) 2020-11-22 Leinster Rugby - Cardiff Rugby (40-5)
- URC (ex-Celtic League, Pro12, Pro14) 2020-11-29 Cardiff Rugby - Glasgow Warriors (10-19)
- URC (ex-Celtic League, Pro12, Pro14) 2020-12-26 Dragons RFC - Cardiff Rugby (12-13)
- URC (ex-Celtic League, Pro12, Pro14) 2021-01-01 Cardiff Rugby - Ospreys (3-17)

## Noms rugby-data non rattachés à une équipe Highlightly (les 40 plus fréquents)

Normal pour les équipes disparues ou absentes de Highlightly. Un nom qui correspond à une équipe actuelle s'ajoute dans `etat/alias-equipes.json`.

- New Zealand (Tests internationaux) : 472 matchs
- Australia (Tests internationaux) : 460 matchs
- South Africa (Tests internationaux) : 375 matchs
- Crusaders (Super Rugby) : 324 matchs
- Waratahs (Super Rugby) : 269 matchs
- Hurricanes (Super Rugby) : 254 matchs
- Chiefs (Super Rugby) : 254 matchs
- Brumbies (Super Rugby) : 252 matchs
- Highlanders (Super Rugby) : 251 matchs
- Reds (Super Rugby) : 245 matchs
- Argentina (Tests internationaux) : 244 matchs
- Blues (Super Rugby) : 242 matchs
- Rebels (Super Rugby) : 133 matchs
- Romania (Tests internationaux) : 126 matchs
- Force (Super Rugby) : 125 matchs
- Australia (Rugby Championship (ex-Tri-Nations)) : 119 matchs
- New Zealand (Rugby Championship (ex-Tri-Nations)) : 119 matchs
- British & Irish Lions (Tests internationaux) : 115 matchs
- South Africa (Rugby Championship (ex-Tri-Nations)) : 115 matchs
- Fiji (Tests internationaux) : 87 matchs
- Western Force (Super Rugby) : 81 matchs
- Canada (Tests internationaux) : 75 matchs
- Samoa (Tests internationaux) : 73 matchs
- Borders (URC (ex-Celtic League, Pro12, Pro14)) : 69 matchs
- United States (Tests internationaux) : 69 matchs
- Northern Bulls (Super Rugby) : 69 matchs
- Auckland Blues (Super Rugby) : 68 matchs
- Queensland Reds (Super Rugby) : 67 matchs
- ACT Brumbies (Super Rugby) : 67 matchs
- Wellington Hurricanes (Super Rugby) : 67 matchs
- Japan (Tests internationaux) : 66 matchs
- Otago Highlanders (Super Rugby) : 66 matchs
- Waikato Chiefs (Super Rugby) : 66 matchs
- New Zealand (Coupe du monde) : 64 matchs
- Drua (Super Rugby) : 61 matchs
- Moana Pasifika (Super Rugby) : 61 matchs
- Australia (Coupe du monde) : 57 matchs
- Kings (URC (ex-Celtic League, Pro12, Pro14)) : 55 matchs
- Coastal Sharks (Super Rugby) : 55 matchs
- Golden Cats (Super Rugby) : 55 matchs

## Déroulement

```
   4.2s  Rattrapage prem 2026 : 46 matchs
   4.7s  Rattrapage prem 2025 : 93 matchs (saison close)
   5.1s  Rattrapage prem 2024 : 93 matchs (saison close)
   5.6s  Rattrapage prem 2023 : 93 matchs (saison close)
   6.3s  Rattrapage prem 2022 : 159 matchs (saison close)
   7.2s  Rattrapage prem 2021 : 159 matchs (saison close)
   8.1s  Rattrapage prem 2020 : 125 matchs (saison close)
   8.4s  Rattrapage urc 2026 : 72 matchs
   9.1s  Rattrapage urc 2025 : 151 matchs (saison close)
  10.0s  Rattrapage urc 2024 : 151 matchs (saison close)
  10.6s  Rattrapage urc 2023 : 151 matchs (saison close)
  11.3s  Rattrapage urc 2022 : 151 matchs (saison close)
  11.9s  Rattrapage urc 2021 : 151 matchs (saison close)
  12.5s  Rattrapage urc 2020 : 97 matchs (saison close)
  12.8s  Rattrapage ccup 2026 : 48 matchs
  13.2s  Rattrapage ccup 2025 : 63 matchs (saison close)
  13.7s  Rattrapage ccup 2024 : 63 matchs (saison close)
  14.3s  Rattrapage ccup 2023 : 63 matchs (saison close)
  15.4s  Rattrapage ccup 2022 : 63 matchs (saison close)
  16.9s  Rattrapage ccup 2021 : 71 matchs (saison close)
  17.5s  Rattrapage ccup 2020 : 39 matchs (saison close)
  17.9s  Rattrapage chal 2026 : 36 matchs
  18.5s  Rattrapage chal 2025 : 51 matchs (saison close)
  18.9s  Rattrapage chal 2024 : 51 matchs (saison close)
  19.4s  Rattrapage chal 2023 : 51 matchs (saison close)
  19.9s  Rattrapage chal 2022 : 51 matchs (saison close)
  20.6s  Rattrapage chal 2021 : 45 matchs (saison close)
  21.1s  Rattrapage chal 2020 : 29 matchs (saison close)
  22.0s  Rattrapage 6n 2026 : 15 matchs (saison close)
  22.6s  Rattrapage 6n 2025 : 15 matchs (saison close)
  22.8s  rugby-data inchangé (6aebab7) : copie locale
```
