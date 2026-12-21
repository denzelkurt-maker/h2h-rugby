# Test Highlightly Rugby (offre gratuite)

Script 1.0 · exécuté le 21/12/2026 19:59 UTC · 9 requêtes sur 14 autorisées · quota restant : 91

Extraits limités à quelques lignes, pour vérifier la structure. Fichier à supprimer après lecture.

## Déroulement

- 1. `/leagues` {'limit': 100, 'offset': 0} : HTTP 200, 28895 octets, 0.6 s, quota 99/100
- 2. `/leagues` {'limit': 100, 'offset': 100} : HTTP 200, 1739 octets, 0.5 s, quota 98/100
- 3. `/matches` {'date': '2026-12-20', 'limit': 100} : HTTP 200, 9595 octets, 0.5 s, quota 97/100
- 4. `/leagues/14400`  : HTTP 200, 320 octets, 0.5 s, quota 96/100
- 5. `/standings` {'leagueId': 14400, 'season': 2026} : HTTP 200, 3220 octets, 0.7 s, quota 95/100
- 6. `/matches` {'leagueId': 14400, 'season': 2020, 'limit': 5} : HTTP 200, 2937 octets, 0.4 s, quota 94/100
- 7. `/leagues/15251`  : HTTP 200, 320 octets, 0.3 s, quota 93/100
- 8. `/standings` {'leagueId': 15251, 'season': 2026} : HTTP 200, 3569 octets, 0.3 s, quota 92/100
- 9. `/matches` {'leagueId': 124179, 'season': 2026, 'limit': 100} : HTTP 200, 21255 octets, 0.5 s, quota 91/100

## 1. Ligues visibles avec l'offre gratuite

108 ligues lues (total annoncé : 108).

Champs d'une ligue : `id`, `logo`, `name`, `seasons`, `seasons[].season`, `country`, `country.code`, `country.name`, `country.logo`

| Cible | Ligue trouvée (id, pays) |
|---|---|
| Top 14 | Top 14 (id 14400, France) |
| Pro D2 | Pro D2 (id 15251, France) |
| Premiership | Premiership Rugby (id 5039, Austria) ; Premiership Rugby Cup (id 9294, England) ; Premiership Rugby (id 11847, England) ; Tennent's Premiership (id 30569, Scotland) |
| URC | United Rugby Championship (id 65460, World) |
| Champions Cup | European Rugby Champions Cup (id 46738, Europe) |
| Challenge Cup | Challenge Cup (id 45036, Europe) |
| Six Nations | Six Nations (id 44185, Europe) ; Six Nations Women (id 47589, Europe) ; Six Nations U20 (id 48440, Europe) ; Six Nations Summer Series U20 (id 119073, Europe) |
| Rugby Championship | Rugby Championship (id 73119, World) |
| Nations Championship | Nations Championship (id 124179, World) |
| Super Rugby Pacific | Super Rugby (id 61205, World) ; Super Rugby Aupiki Women (id 116520, World) |
| Coupe du monde | World Cup (id 59503, World) ; World Cup Women (id 60354, World) ; Seven's World Cup (id 73970, World) ; Seven's World Cup Women (id 74821, World) |
| Japan League One | **absente** |
| Pacific Nations Cup | Pacific Nations Cup (id 77374, World) |
| Super Rugby Americas | Americas Pacific Challenge (id 79076, World) |

<details><summary>Toutes les ligues</summary>

- 1635 · Top 12 · Argentina
- 2486 · Shute Shield · Australia
- 4188 · Super W Women · Australia
- 5039 · Premiership Rugby · Austria
- 8443 · 1. Liga · World
- 9294 · Premiership Rugby Cup · England
- 10145 · Varsity Match · England
- 10996 · Greene King IPA Championship · England
- 11847 · Premiership Rugby · England
- 12698 · Championship Cup · England
- 13549 · Premier 15s Women · England
- 14400 · Top 14 · France
- 15251 · Pro D2 · France
- 16102 · Supersevens · France
- 16953 · Didi 10 · Georgia
- 17804 · 1. Bundesliga · Germany
- 22059 · Coppa Italia · Italy
- 22910 · Top10 · Italy
- 23761 · Top League · Japan
- 24612 · Ereklasse · Netherlands
- 25463 · Mitre 10 Cup · World
- 26314 · Ekstraliga · Poland
- 27165 · CN Honra · Portugal
- 28016 · SuperLiga · Romania
- 28867 · Premier League · Russia
- 30569 · Tennent's Premiership · Scotland
- 31420 · Super 6 · Scotland
- 32271 · Currie Cup · World
- 35675 · Super Liga Americana · World
- 36526 · División de Honor · Spain
- 38228 · Major League Rugby · USA
- 41632 · Premiership Rugby · Wales
- 44185 · Six Nations · Europe
- 45036 · Challenge Cup · Europe
- 46738 · European Rugby Champions Cup · Europe
- 47589 · Six Nations Women · Europe
- 48440 · Six Nations U20 · Europe
- 49291 · Rugby Europe Trophy · Europe
- 50142 · Rugby Europe Championship · Europe
- 51844 · Seven's Europe Series - Russia · Europe
- 55248 · Seven's Europe Series - Poland · Europe
- 56099 · Seven's Europe Series Women - Russia · Europe
- 59503 · World Cup · World
- 60354 · World Cup Women · World
- 61205 · Super Rugby · World
- 62056 · All Ireland League · Ireland
- 62907 · Heartland Championships · World
- 63758 · Olympic Games 7's · World
- 64609 · Seven's Olympic Games Women · World
- 65460 · United Rugby Championship · World
- 66311 · Supersevens 2 · France
- 67162 · Supersevens 3 · France
- 68013 · Nationale · France
- 68864 · Bunnings NPC · World
- 69715 · Seven's Europe Series - Portugal · Europe
- 70566 · Seven's Europe Series Women - Portugal · Europe
- 71417 · Europe Super Cup · Europe
- 72268 · Friendly International · World
- 73119 · Rugby Championship · World
- 73970 · Seven's World Cup · World
- 74821 · Seven's World Cup Women · World
- 75672 · Lions Tour · World
- 77374 · Pacific Nations Cup · World
- 79076 · Americas Pacific Challenge · World
- 79927 · Autumn Nations Cup · World
- 80778 · Pro14 Rainbow Cup · World
- 81629 · Supersevens Finals · World
- 82480 · Club Friendly · World
- 83331 · Friendly International Women · World
- 87586 · World Championship U20 · World
- 88437 · Seven's Commonwealth Games · World
- 89288 · Seven's Commonwealth Games Women · World
- 91841 · Seven's Pan American Games · World
- 92692 · Seven's Pan American Games Women · World
- 94394 · Seven's World Series - Australia · World
- 95245 · Seven's World Series - Dubai · World
- 96096 · Seven's World Series - South Africa · World
- 96947 · Seven's World Series - New Zealand · World
- 97798 · Seven's World Series - USA · World
- 98649 · Seven's World Series - Hong Kong · World
- 100351 · Seven's World Series - England · World
- 102053 · Seven's World Series - Canada · World
- 102904 · Seven's World Series - Singapore · World
- 103755 · Seven's World Series - France · World
- 104606 · Seven's World Series Women - Dubai · World
- 105457 · Seven's World Series Women - Australia · World
- 106308 · Seven's World Series Women - USA · World
- 108010 · Seven's World Series Women - Canada · World
- 108861 · Seven's World Series Women - France · World
- 109712 · Seven's World Series Women - South Africa · World
- 110563 · Seven's World Series Women - New Zealand · World
- 111414 · Seven's World Series - Spain · World
- 112265 · Seven's World Series Women - Spain · World
- 113116 · Seven's World Series - Canada 2 · World
- 113967 · Seven's World Series Women - Canada 2 · World
- 114818 · Seven's World Series - Dubai 2 · World
- 115669 · Seven's World Series Women - Dubai 2 · World
- 116520 · Super Rugby Aupiki Women · World
- 117371 · Kenya Cup · Kenya
- 118222 · Rugby Europe Conference · Europe
- 119073 · Six Nations Summer Series U20 · Europe
- 119924 · U20 Trophy · World
- 120775 · WXV 1 Women · World
- 121626 · WXV 2 Women · World
- 122477 · WXV 3 Women · World
- 123328 · Elite 1 Women · France
- 124179 · Nations Championship · World
- 125030 · World Rugby Nations Cup · World

</details>

## 2. Matchs du 2026-12-20

18 matchs lus (total annoncé : 18).

Champs d'un match : `id`, `week`, `date`, `country`, `country.code`, `country.name`, `country.logo`, `state`, `state.score`, `state.description`, `awayTeam`, `awayTeam.id`, `awayTeam.logo`, `awayTeam.name`, `homeTeam`, `homeTeam.id`, `homeTeam.logo`, `homeTeam.name`, `league`, `league.id`, `league.logo`, `league.name`, `league.season`

Par ligue : CN Honra (1), División de Honor (5), Elite 1 Women (2), Greene King IPA Championship (1), Premier 15s Women (2), Premiership Rugby (1), Top 14 (1), Top League (4), Top10 (1)

Exemple :

```json
{
 "id": 46092646,
 "week": "12",
 "date": "2026-12-20T20:05:00.000Z",
 "country": {
  "code": "FR",
  "name": "France",
  "logo": "http://highlightly.net/rugby/images/countries/FR.svg"
 },
 "state": {
  "score": "7 - 30",
  "description": "Finished"
 },
 "awayTeam": {
  "id": 90139,
  "logo": "https://highlightly.net/rugby/images/teams/90139.png",
  "name": "Section Paloise"
 },
 "homeTeam": {
  "id": 82480,
  "logo": "https://highlightly.net/rugby/images/teams/82480.png",
  "name": "Bordeaux Begles"
 },
 "league": {
  "id": 14400,
  "logo": "https://highlightly.net/rugby/images/leagues/14400.png",
  "name": "Top 14",
  "season": 2026
 }
}
```

## 3. Top 14

Saisons annoncées : [2024, 2023, 2021, 2022, 2020, 2026, 2025]

Classement, saison 2026 :

- champ contenant « bonus » : non
- structure : `groups`, `groups[].name`, `groups[].standings`, `groups[].standings[].team`, `groups[].standings[].wins`, `groups[].standings[].draws`, `groups[].standings[].loses`, `groups[].standings[].points`, `groups[].standings[].position`, `groups[].standings[].gamesPlayed`, `groups[].standings[].scoredPoints`, `groups[].standings[].receivedPoints`, `league`, `league.id`, `league.logo`, `league.name`, `league.season`

```json
{
 "groups": [
  {
   "name": "Top 14 26/27",
   "standings": [
    {
     "team": {
      "id": 90139,
      "logo": "https://highlightly.net/rugby/images/teams/90139.png",
      "name": "Section Paloise"
     },
     "wins": 9,
     "draws": 0,
     "loses": 3,
     "points": 42,
     "position": 1,
     "gamesPlayed": 12,
     "scoredPoints": 458,
     "receivedPoints": 307
    },
    {
     "team": {
      "id": 91841,
      "logo": "https://highlightly.net/rugby/images/teams/91841.png",
      "name": "Stade Toulousain"
     },
     "wins": 8,
     "draws": 0,
     "loses": 4,
     "points": 38,
     "position": 2,
     "gamesPlayed": 12,
     "scoredPoints": 356,
     "receivedPoints": 288
    },
    {
     "team": {
      "id": 86735,
      "logo": "https://highlightly.net/rugby/images/teams/86735.png",
      "name": "Lyon"
     },
     "wins": 8,
     "draws": 0,
     "loses": 4,
     "points": 36,
     "position": 3,
     "gamesPlayed": 12,
     "scoredPoints": 374,
     "receivedPoints": 330
    },
    {
     "team": {
      "id": 87586,
      "logo": "https://highlightly.net/rugby/images/teams/87586.png",
      "name": "Montpellier"
     },
     "wins": 7,
     "draws": 0,
     "loses": 5,
     "points": 33,
     "position": 4,
     "gamesPlayed": 12,
     "scoredPoints": 344,
     "receivedPoints": 253
    },
    {
     "team": {
      "id": 82480,
      "logo": "https://highlightly.net/rugby/images/teams/82480.png",
      "name": "Bordeaux Begles"
     },
     "wins": 7,
     "draws": 0,
     "loses": 5,
     "points": 32,
     "position": 5,
     "gamesPlayed": 12,
     "scoredPoints": 326,
     "receivedPoints": 267
    },
    {
     "team": {
      "id": 88437,
      "logo": "https://highlightly.net/rugby/images/teams/88437.png",
      "name": "RC Toulon"
     },
     "wins": 6,
     "draws": 0,
     "loses": 6,
     "points": 31,
     "position": 6,
     "gamesPlayed": 12,
     "scoredPoints": 288,
     "receivedPoints": 271
    },
    {
     "team": {
      "id": 81629,
      "logo": "https://highlightly.net/rugby/images/teams/81629.png",
      "name": "Aviron Bayonnais"
     },
     "wins": 6,
     "draws": 0,
     "loses": 6,
     "points": 30,
     "position": 7,
     "gamesPlayed": 12,
     "scoredPoints": 380,
     "receivedPoints": 363
    },
    {
     "team": {
      "id": 85033,
      "logo": "https://highlightly.net/rugby/images/teams/85033.png",
      "name": "Clermont"
     },
     "wins": 6,
     "draws": 0,
     "loses": 6,
 
```

Profondeur : saison la plus ancienne 2020, 188 matchs annoncés.

## 3. Pro D2

Saisons annoncées : [2020, 2021, 2022, 2023, 2025, 2024, 2026]

Classement, saison 2026 :

- champ contenant « bonus » : non
- structure : `groups`, `groups[].name`, `groups[].standings`, `groups[].standings[].team`, `groups[].standings[].wins`, `groups[].standings[].draws`, `groups[].standings[].loses`, `groups[].standings[].points`, `groups[].standings[].position`, `groups[].standings[].gamesPlayed`, `groups[].standings[].scoredPoints`, `groups[].standings[].receivedPoints`, `league`, `league.id`, `league.logo`, `league.name`, `league.season`

```json
{
 "groups": [
  {
   "name": "Pro D2 26/27",
   "standings": [
    {
     "team": {
      "id": 622865,
      "logo": "https://highlightly.net/rugby/images/teams/622865.png",
      "name": "US Oyonnax"
     },
     "wins": 13,
     "draws": 0,
     "loses": 2,
     "points": 61,
     "position": 1,
     "gamesPlayed": 15,
     "scoredPoints": 579,
     "receivedPoints": 282
    },
    {
     "team": {
      "id": 101202,
      "logo": "https://highlightly.net/rugby/images/teams/101202.png",
      "name": "Provence Rugby"
     },
     "wins": 12,
     "draws": 1,
     "loses": 2,
     "points": 55,
     "position": 2,
     "gamesPlayed": 15,
     "scoredPoints": 494,
     "receivedPoints": 344
    },
    {
     "team": {
      "id": 97798,
      "logo": "https://highlightly.net/rugby/images/teams/97798.png",
      "name": "Grenoble FC"
     },
     "wins": 10,
     "draws": 0,
     "loses": 5,
     "points": 44,
     "position": 3,
     "gamesPlayed": 15,
     "scoredPoints": 428,
     "receivedPoints": 397
    },
    {
     "team": {
      "id": 104606,
      "logo": "https://highlightly.net/rugby/images/teams/104606.png",
      "name": "Valence Romans"
     },
     "wins": 8,
     "draws": 0,
     "loses": 7,
     "points": 41,
     "position": 4,
     "gamesPlayed": 15,
     "scoredPoints": 535,
     "receivedPoints": 373
    },
    {
     "team": {
      "id": 83331,
      "logo": "https://highlightly.net/rugby/images/teams/83331.png",
      "name": "CA Brive"
     },
     "wins": 9,
     "draws": 0,
     "loses": 6,
     "points": 40,
     "position": 5,
     "gamesPlayed": 15,
     "scoredPoints": 472,
     "receivedPoints": 369
    },
    {
     "team": {
      "id": 93543,
      "logo": "https://highlightly.net/rugby/images/teams/93543.png",
      "name": "Aurillac"
     },
     "wins": 8,
     "draws": 0,
     "loses": 7,
     "points": 40,
     "position": 6,
     "gamesPlayed": 15,
     "scoredPoints": 554,
     "receivedPoints": 468
    },
    {
     "team": {
      "id": 92692,
      "logo": "https://highlightly.net/rugby/images/teams/92692.png",
      "name": "Angouleme"
     },
     "wins": 8,
     "draws": 1,
     "loses": 6,
     "points": 39,
     "position": 7,
     "gamesPlayed": 15,
     "scoredPoints": 445,
     "receivedPoints": 362
    },
    {
     "team": {
      "id": 80778,
      "logo": "https://highlightly.net/rugby/images/teams/80778.png",
      "name": "Agen"
     },
     "wins": 8,
     "draws": 0,
     "loses": 7,
     "po
```

## 4. Nations Championship 2026

42 matchs lus ; avec score : 42 (indicatif).

```json
{
 "id": 45285047,
 "week": "1",
 "date": "2026-07-04T07:10:00.000Z",
 "country": {
  "code": "World",
  "name": "World",
  "logo": "http://highlightly.net/rugby/images/countries/World.png"
 },
 "state": {
  "score": "34 - 32",
  "description": "Finished"
 },
 "awayTeam": {
  "id": 330121,
  "logo": "https://highlightly.net/rugby/images/teams/330121.png",
  "name": "France"
 },
 "homeTeam": {
  "id": 396499,
  "logo": "https://highlightly.net/rugby/images/teams/396499.png",
  "name": "New Zealand"
 },
 "league": {
  "id": 124179,
  "logo": null,
  "name": "Nations Championship",
  "season": 2026
 }
}
```

