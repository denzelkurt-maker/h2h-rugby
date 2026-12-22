# Test des sources actualités et joueurs

Script 1.0 · 22/12/2026 00:24 UTC · fichier à supprimer après lecture.

## A. Flux d'actualités

*Rugby : nombre de titres contenant un mot du rugby (utile pour les flux généralistes).

| Zone | Source | État | Articles | Dernier article (UTC) | Rugby* | Images | Langue | robots.txt | Adresse retenue |
|---|---|---|---|---|---|---|---|---|---|
| France | L'Équipe | OK | 50 | 21/12/2026 22:49 | 16 | 50 | fr-fr | robots.txt absent ou illisible | `https://dwh.lequipe.fr/api/edito/rss?path=/Rugby/` |
| France | Rugbyrama | OK | 100 | 21/12/2026 18:51 | 94 | 100 | fr | autorisé | `https://www.rugbyrama.fr/rss.xml` |
| France | Le Rugbynistère | OK | 100 | 21/12/2026 16:55 | 62 | 100 | fr | autorisé | `https://www.lerugbynistere.fr/rss` |
| France | RMC Sport | OK | 30 | 21/12/2026 15:27 | 13 | 30 | fr | autorisé | `https://rmcsport.bfmtv.com/rss/rugby/` |
| France | franceinfo | OK | 20 | 21/12/2026 05:00 | 13 | 20 | ? | autorisé | `https://www.francetvinfo.fr/sports/rugby.rss` |
| France | 20 Minutes | OK | 20 | 21/12/2026 10:37 | 8 | 19 | fr | autorisé | `https://www.20minutes.fr/feeds/rss-rugby.xml` |
| France | Eurosport | ÉCHEC : HTTPError HTTP Error 404: Not Found | | | | | | | |
| France | Le Figaro | OK | 20 | 21/12/2026 17:48 | 10 | 12 | fr | autorisé | `https://www.lefigaro.fr/rss/figaro_rugby.xml` |
| France | Ouest-France | OK | 10 | 21/12/2026 23:31 | 2 | 10 | fr | **INTERDIT par robots.txt** | `https://www.ouest-france.fr/rss-en-continu.xml?sport=rugby` |
| France | Sud Ouest | OK | 20 | 21/12/2026 17:15 | 7 | 20 | fr-FR | autorisé | `https://www.sudouest.fr/sport/rugby/rss.xml` |
| Angleterre | BBC Sport (anglais) | OK | 27 | 21/12/2026 18:53 | 4 | 27 | en-gb | autorisé | `https://feeds.bbci.co.uk/sport/rugby-union/english/rss.xml` |
| Monde | BBC Sport (rugby à XV) | OK | 44 | 21/12/2026 18:53 | 13 | 44 | en-gb | autorisé | `https://feeds.bbci.co.uk/sport/rugby-union/rss.xml` |
| Angleterre | The Guardian | OK | 20 | 20/12/2026 17:15 | 11 | 20 | en-gb | autorisé | `https://www.theguardian.com/sport/rugby-union/rss` |
| Angleterre | The Independent | OK | 0 | ? | 0 | 0 | en-gb | autorisé | `https://www.independent.co.uk/sport/rugby/rugby-union/rss` |
| Monde | RugbyPass | ÉCHEC : HTTPError HTTP Error 404: Not Found ; ParseError not well-formed (invalid token): line 1, column 43 | | | | | | | |
| Monde | Planet Rugby | OK | 10 | 21/12/2026 18:56 | 7 | 10 | en-gb | autorisé | `https://www.planetrugby.com/feed` |
| Monde | World Rugby | ÉCHEC : HTTPError HTTP Error 404: Not Found ; HTTPError HTTP Error 404: Not Found | | | | | | | |
| Irlande | RTÉ | OK | 50 | 21/12/2026 16:21 | 15 | 50 | en-ie | autorisé | `https://www.rte.ie/feeds/rss/?index=/sport/rugby/` |
| Irlande | BBC Sport (irlandais) | OK | 24 | 21/12/2026 17:38 | 7 | 24 | en-gb | autorisé | `https://feeds.bbci.co.uk/sport/rugby-union/irish/rss.xml` |
| Irlande | Irish Examiner | ÉCHEC : ParseError not well-formed (invalid token): line 1, column 26 ; ParseError not well-formed (invalid token): line 1, column 26 | | | | | | | |
| Écosse | BBC Sport (écossais) | OK | 24 | 20/12/2026 16:47 | 6 | 24 | en-gb | autorisé | `https://feeds.bbci.co.uk/sport/rugby-union/scottish/rss.xml` |
| Galles | BBC Sport (gallois) | OK | 45 | 21/12/2026 15:13 | 10 | 45 | en-gb | autorisé | `https://feeds.bbci.co.uk/sport/rugby-union/welsh/rss.xml` |
| Galles | WalesOnline | OK | 25 | 21/12/2026 17:02 | 8 | 25 | en-gb | autorisé | `https://www.walesonline.co.uk/sport/rugby/?service=rss` |
| Italie | OnRugby | OK | 10 | 21/12/2026 17:20 | 2 | 0 | it-IT | autorisé | `https://www.onrugby.it/feed/` |
| Nouvelle-Zélande | RNZ (sport) | OK | 9 | 21/12/2026 23:37 | 0 | 0 | ? | autorisé | `https://www.rnz.co.nz/rss/sport.xml` |
| Nouvelle-Zélande | NZ Herald | OK | 10 | 21/12/2026 18:00 | 6 | 10 | en | autorisé | `https://www.nzherald.co.nz/arc/outboundfeeds/rss/section/sport/rugby/?outputType=xml` |
| Nouvelle-Zélande | Stuff | OK | 42 | 21/12/2026 15:00 | 27 | 42 | ? | autorisé | `https://www.stuff.co.nz/rss/sport/rugby` |
| Afrique du Sud | News24 | ÉCHEC : URLError <urlopen error [Errno -2] Name or service not known> ; URLError <urlopen error [Errno -2] Name or service not known> | | | | | | | |
| Afrique du Sud | SA Rugby Magazine | OK | 10 | 21/12/2026 14:14 | 1 | 10 | en-US | autorisé | `https://www.sarugbymag.co.za/feed/` |
| Australie | Sydney Morning Herald | OK | 20 | 20/12/2026 06:00 | 10 | 20 | en-AU | autorisé | `https://www.smh.com.au/rss/sport/rugby-union.xml` |
| Australie | ABC (sport) | OK | 25 | 21/12/2026 23:36 | 0 | 25 | en-AU | autorisé | `https://www.abc.net.au/news/feed/2942460/rss.xml` |
| Argentine | Olé | OK | 10 | 18/12/2026 20:19 | 7 | 10 | es-AR | autorisé | `https://www.ole.com.ar/rss/rugby/` |
| Argentine | La Nación | OK | 4 | 21/12/2026 14:41 | 2 | 4 | es | autorisé | `https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/deportes/rugby/?outputType=xml` |
| Japon | The Japan Times | OK | 5 | 27/02/2025 06:53 | 0 | 5 | en-US | autorisé | `https://www.japantimes.co.jp/feed/topstories/` |
| Fidji | FBC News | OK | 10 | 21/12/2026 23:59 | 0 | 0 | en-GB | autorisé | `https://www.fbcnews.com.fj/feed/` |
| Fidji | The Fiji Times | ÉCHEC : HTTPError HTTP Error 404: Not Found ; ParseError not well-formed (invalid token): line 11, column 5 | | | | | | | |

### Exemples de titres (3 premiers)

- **L'Équipe** : « Clément Maynadier, ex-talonneur de l'UBB devenu ostréiculteur par hasard : « Le mot d'ordr » · « Le débrief de Michalak : «On a un Championnat passionnant» » · « « Tout mettre en oeuvre pour contribuer au maintien dans l'élite d'un club historique » :  »
- **Rugbyrama** : « Top 14 / XV de France. "Penaud, les tourments d’un génie". Blessures, concurrence et légèr » · « La crème de la crème - Jiuta Wainiqolo, Théo Attissogbe, Louis Bielle-Biarrey : votez pour » · « XV de France - Axel Despérès brille, Yoram Moefana et Nicolas Depoortere meurtris, Baptist »
- **Le Rugbynistère** : « AMATEUR. Antoine Dupont, Tolot... Qui sont les meilleurs marqueurs d’essais et réalisateur » · « TOP 14. Pau et La Rochelle à la lutte pour s’offrir le meilleur finisseur de Pro D2 ? » · « Racing 92-Stade Français : à quelle heure et sur quelle chaîne voir le derby francilien de »
- **RMC Sport** : « UBB: suspicion de fracture du plancher orbital pour Depoortère » · « Top 14: une colocation avec un intendant, l'étonnante méthode utilisée par Bayonne pour su » · « UBB 7 - 30 PAU : "Surpris par notre FAIBLESSE" lance le manager bordelais »
- **franceinfo** : « Le sacre européen des handballeuses françaises, des surprises en Coupe de France, Pau nouv » · « Touché aux cervicales, le joueur du rugby du Stade français Tanginoa Halaifonua "a quasime » · « Le joueur du Stade français Tanginoa Halaifonua touché aux cervicales lors du choc face à  »
- **20 Minutes** : « Stade Français : Nouvelles rassurantes pour Tanginoa Halaifonua, qui va pouvoir quitter l’ » · « Top 14 2026/27 : Le classement après la 12e journée de championnat de France de rugby à XV » · « Stade Toulousain : « Il était en danger »… Inquiétude sur l’avenir de Barassi après une no »
- **Le Figaro** : « Top 14 : touché au plancher orbital, Depoortere pourrait être absent plusieurs semaines » · « Top 14 : quand un international palois fonce aux vestiaires en pensant, à tort, que l’arbi » · « Top 14 : «Surpris par notre faiblesse», le manager de l’UBB inquiet après la large défaite »
- **Ouest-France** : « Les États-Unis durcissent les restrictions sur les exportations de puces vers la Chine » · « Premier League. En grande forme Aston Villa enchaîne avec une victoire face à Chelsea » · « Une administratrice « astucieuse » : qui est Catherine Pollard, la Guyanienne qui devient  »
- **Sud Ouest** : « Pour la Section Paloise, le chemin est encore long mais pas nouveau : « On récolte le frui » · « Top 14 : une vague de prolongations et quelques départs en perspective à la Section Palois » · « XV de France : Uini Atonio ferait partie des techniciens sondés pour prendre la suite de W »
- **BBC Sport (anglais)** : « Sale set sail, Itoje's retro role and a dual-sport draw - Prem talking points » · « Byrne joins Castres on loan for rest of season » · « Baxter pleased Exeter 'turned up' in Saints draw »
- **BBC Sport (rugby à XV)** : « Sale set sail, Itoje's retro role and a dual-sport draw - Prem talking points » · « Baxter pleased Exeter 'turned up' in Saints draw » · « Four festive derbies key for Welsh URC prospects »
- **The Guardian** : « Bristol hold off Harlequins to move into title contention before Barrett era starts » · « Saracens go second after Daly and George dampen Gloucester’s fast start » · « Medical records, neurologist letters, MRI scans and raw data: what else were rugby’s brain »
- **The Independent** : 
- **Planet Rugby** : « All Blacks: Jordie Barrett snubbed as best player as self-inflicted wounds hurt Dave Renni » · « Carlos Spencer’s ‘tough’ verdict on All Blacks’ campaign as he reveals his thoughts on Dav » · « England great slams Springboks fans’ ‘Trumpian tendency’ as he reveals his ‘Christmas wish »
- **RTÉ** : « Munster sign out-half Thompson on a short-term deal » · « Lancaster hails 'west of Ireland defiance' after big win » · « Fast start helps Wolfhounds edge past Clovers in Cork »
- **BBC Sport (irlandais)** : « Munster sign fly-half Thompson on short-term deal » · « Holders Wolfhounds beat Clovers in Irish derby » · « McNabney keen to build on Ulster's winning run »
- **BBC Sport (écossais)** : « Edinburgh performance 'bodes well' while Glasgow 'fall well short' » · « Connacht beat Edinburgh in nine-try thriller » · « Sheehan treble as seven-try Leinster beat Glasgow »
- **BBC Sport (gallois)** : « Ex-Wales captain Dallavalle leaves Gloucester-Hartpury » · « Four festive derbies key for Welsh URC prospects » · « Thunder beat Lightning with last kick of Welsh derby »
- **WalesOnline** : « Wales unearth raft of future stars as 14 players namechecked by coach who knows » · « Forgotten Welsh rugby star finally returns after career derailed two years ago » · « Banned Springboks coach Rassie Erasmus takes fight to World Rugby in public move »
- **OnRugby** : « Argentina, capitan Montoya striglia i suoi: “Questo 2026? Ci sono mancate tante cose…” » · « Serie A Elite: gli highlights della 7a giornata della regular season » · « Verso la Rugby World Cup 2027: tutti i debuttanti a livello internazionale nel 2026 »
- **RNZ (sport)** : « Black Caps' unlikely attack puts New Zealand in front » · « F1: Lawson keen to follow Verstappen to Daytona » · « What the cricket world is saying after Black Caps’ thrilling test win »
- **NZ Herald** : « Rugby World Cup 2027: Chile’s Kiwi assistant Jake Mangin eager to face All Blacks » · « New Zealand’s dream weekend at Global Youth Sevens » · « All Blacks’ 2026 season: Breaking down the key numbers from Dave Rennie’s first season »
- **Stuff** : « Three simple changes that would make sport better next year » · « 'The world’s a bit of a sadder place': Sister’s tribute after Kiwi dies at Hyrox race » · « The big questions facing the All Blacks ahead of the World Cup »
- **SA Rugby Magazine** : « Watch: Sacha, the ‘astonishing’ » · « Rassie: Sometimes you must take on the system » · « Saffas Abroad: Bok scrummie gets snow experience »
- **Sydney Morning Herald** : « Most players fear the pain of a brutal pre-season. Henry O’Donnell couldn’t wait » · « Wallabies lock Frost signs French deal as Williams eyes European move » · « ‘We’d be crazy not to’: Rugby Australia urged to snap up outgoing Storm supremo »
- **ABC (sport)** : « Murphy and Konstas called into Aussie Test squad after injuries » · « Green run-out 'changed the momentum' leading to famous NZ win » · « Lauren Jackson to be inducted into FIBA Hall of Fame »
- **Olé** : « Los Pumas 7’s, a revalidar el título en el Súper Seven de Mar del Plata: cuándo y qué equi » · « Fue parte de los Pumas de Bronce y ahora asumirá como presidente de la URBA » · « Mundial M20 2027: nuevo formato y camino definido para Los Pumitas »
- **La Nación** : « Argentinos en Europa: Facundo Isa sobresale en Pau, el sorprendente líder del Top 14 de Fr » · « Brilló junto con Hugo Porta, fue “plomo” de Sumo y lloró los últimos 5 minutos de una vict » · « El try de Marcos Moneta en Hong Kong que selló un título histórico para los Pumas 7s »
- **The Japan Times** : « Nissan management shake-up plans reported as sharks circle » · « Japanese sake brewery to make foray into Indian market » · « Toyota eyes lunar rover powered by regenerative fuel-cell tech »
- **FBC News** : « Panapasa handed suspended sentence » · « Musk, SpaceX to give shares to millions of US children » · « State delays appeal case against former AG »

## B. Highlightly : fiche d'un match

- `/matches` {'leagueId': 14400, 'date': '2026-12-20', 'limit': 5} : HTTP 200, quota restant 99
- `/matches/46092646`  : HTTP 200, quota restant 98
- **Top 14, match 46092646** : compositions « lineup » présent : oui ; « player » : non ; « events » : non ; « statistics » : non
  - champs : `predictions`, `venue`, `venue.city`, `venue.name`, `venue.country`, `venue.capacity`, `forecast`, `forecast.status`, `forecast.temperature`, `referee`, `referee.name`, `referee.nationality`, `lineups`, `lineups.away`, `lineups.away.initialLineup [15]`, `lineups.away.initialLineup[].name`, `lineups.away.initialLineup[].birth`, `lineups.away.initialLineup[].height`, `lineups.away.initialLineup[].position`, `lineups.away.initialLineup[].shortName`, `lineups.away.initialLineup[].countryName`, `lineups.away.initialLineup[].shirtNumber`, `lineups.away.substitutions [8]`, `lineups.away.substitutions[].name`, `lineups.away.substitutions[].birth`, `lineups.away.substitutions[].height`, `lineups.away.substitutions[].position`, `lineups.away.substitutions[].shortName`, `lineups.away.substitutions[].countryName`, `lineups.away.substitutions[].shirtNumber`, `lineups.home`, `lineups.home.initialLineup [15]`, `lineups.home.initialLineup[].name`, `lineups.home.initialLineup[].birth`, `lineups.home.initialLineup[].height`, `lineups.home.initialLineup[].position`, `lineups.home.initialLineup[].shortName`, `lineups.home.initialLineup[].countryName`, `lineups.home.initialLineup[].shirtNumber`, `lineups.home.substitutions [8]`, `lineups.home.substitutions[].name`, `lineups.home.substitutions[].birth`, `lineups.home.substitutions[].height`, `lineups.home.substitutions[].position`, `lineups.home.substitutions[].shortName`, `lineups.home.substitutions[].countryName`, `lineups.home.substitutions[].shirtNumber`, `id`, `week`, `date`, `country`, `country.code`, `country.name`, `country.logo`, `state`, `state.score`, `state.description`, `awayTeam`, `awayTeam.id`, `awayTeam.logo`, `awayTeam.name`, `homeTeam`, `homeTeam.id`, `homeTeam.logo`, `homeTeam.name`, `league`, `league.id`, `league.logo`, `league.name`, `league.season`
- `/matches` {'leagueId': 15251, 'date': '2026-12-18', 'limit': 5} : HTTP 200, quota restant 97
- `/matches/45913936`  : HTTP 200, quota restant 96
- **Pro D2, match 45913936** : compositions « lineup » présent : oui ; « player » : non ; « events » : non ; « statistics » : non
  - champs : `predictions`, `predictions.live [0]`, `predictions.prematch [4]`, `predictions.prematch[].type`, `predictions.prematch[].modelType`, `predictions.prematch[].description`, `predictions.prematch[].generatedAt`, `predictions.prematch[].probabilities`, `predictions.prematch[].probabilities.away`, `predictions.prematch[].probabilities.home`, `venue`, `venue.city`, `venue.name`, `venue.country`, `venue.capacity`, `forecast`, `forecast.status`, `forecast.temperature`, `referee`, `referee.name`, `referee.nationality`, `lineups`, `lineups.away`, `lineups.away.initialLineup [15]`, `lineups.away.initialLineup[].name`, `lineups.away.initialLineup[].birth`, `lineups.away.initialLineup[].height`, `lineups.away.initialLineup[].position`, `lineups.away.initialLineup[].shortName`, `lineups.away.initialLineup[].countryName`, `lineups.away.initialLineup[].shirtNumber`, `lineups.away.substitutions [8]`, `lineups.away.substitutions[].name`, `lineups.away.substitutions[].birth`, `lineups.away.substitutions[].height`, `lineups.away.substitutions[].position`, `lineups.away.substitutions[].shortName`, `lineups.away.substitutions[].countryName`, `lineups.away.substitutions[].shirtNumber`, `lineups.home`, `lineups.home.initialLineup [15]`, `lineups.home.initialLineup[].name`, `lineups.home.initialLineup[].birth`, `lineups.home.initialLineup[].height`, `lineups.home.initialLineup[].position`, `lineups.home.initialLineup[].shortName`, `lineups.home.initialLineup[].countryName`, `lineups.home.initialLineup[].shirtNumber`, `lineups.home.substitutions [8]`, `lineups.home.substitutions[].name`, `lineups.home.substitutions[].birth`, `lineups.home.substitutions[].height`, `lineups.home.substitutions[].position`, `lineups.home.substitutions[].shortName`, `lineups.home.substitutions[].countryName`, `lineups.home.substitutions[].shirtNumber`, `id`, `week`, `date`, `country`, `country.code`, `country.name`, `country.logo`, `state`, `state.score`, `state.description`, `awayTeam`, `awayTeam.id`, `awayTeam.logo`, `awayTeam.name`, `homeTeam`, `homeTeam.id`, `homeTeam.logo`, `homeTeam.name`, `league`, `league.id`, `league.logo`, `league.name`, `league.season`

4 requêtes Highlightly.
