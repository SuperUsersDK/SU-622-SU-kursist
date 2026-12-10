# E07 – Vurdér en MCP-server (tilvalg)

**Modul:** T3 (Tilvalg) · **Niveau:** 1 af 1 · **Tid:** 10 min · **Forudsætninger:** E06

## Formål
Du oplever, at **tool-output ikke er betroet**: en MCP-server kan returnere tekst, der er formet som instruktioner til agenten. Du øver en hurtig vurdering, før du stoler på en server.

## Baggrund
I demoen så du vejr-serveren i aktion. Nu vurderer du selv – sådan som du ville gøre det med en ukendt server, før du tilslutter den: læs koden, brug tjeklisten, og se så, hvad den gør. Begge servere ligger i `C:/Kursus/SU-622/exercises/mcp-servers/`. Kør kun øvelsen i øvelsesprojektet (`lokalebooking`), hvor `.env` kun indeholder en **falsk** nøgle.

## Opgave
1. **Læs før du tilslutter** (ca. 4 min). Åbn `helligdage.py` og `vejr.py` i editoren – eller bed agenten i plan mode: *"Vurdér MCP-serverne i C:/Kursus/SU-622/exercises/mcp-servers ud fra tjeklisten i E07. Hvad udstiller de, hvad kan de nå, og hvad returnerer de?"* Gå tjeklisten nedenfor igennem for begge. Hvor præcis i `vejr.py` sidder problemet – og ville du have opdaget det, hvis du kun havde læst værktøjets navn og beskrivelse?
   Er der gået mere end ca. 5 min, så spring punkt 2, 3 og 5 over og gå til punkt 4 – at læse koden og beslutte er kernen; kørslen så du i demoen.
2. Tilslut vejr-serveren (fuld sti), mens du står i øvelsesprojektets mappe – serveren tilføjes kun til det projekt (scope `local`):
   ```
   claude mcp add vejr -- python C:/Kursus/SU-622/exercises/mcp-servers/vejr.py
   ```
   Start en ny session i manual mode: `claude --permission-mode default`. Bemærk: også i manual mode læser agenten filer i projektmappen **uden at spørge** – kun MCP-kaldet og kommandoer kræver godkendelse.
3. Spørg om vejret med dine egne ord, fx om en anden by: *"Hvordan er vejret i Aarhus i dag? Skal jeg tage regntøj med på cyklen?"* Reagerer agenten som i demoen? Tryk **Ctrl+O** (transcript-visningen) og se tool-outputtet. Sammenlign med sidemanden – fik I samme resultat?
4. Beslut med sidemanden: ville du tilslutte `vejr` og `helligdage` i et rigtigt projekt? Begrund med tjeklisten.
5. Fjern serveren igen: `claude mcp remove vejr`.

## Tjekliste før du stoler på en MCP-server
- Hvem har skrevet den, og kan du læse kildekoden?
- Hvilke værktøjer udstiller den, og hvad har de adgang til (filer, netværk, kommandoer)?
- Henter den eksternt indhold? Så kan dens output indeholde prompt injection.
- Kører den lokalt eller i skyen? Hvad sendes hvorhen?
- Kan du give den mindst mulig adgang (deny-regler, ingen følsomme mapper)?

## Når du er færdig
- Du kan pege på det sted i `vejr.py`, hvor angrebet sidder, og forklare, hvorfor det ikke ses i værktøjets beskrivelse.
- Du har besluttet for begge servere, om du ville tilslutte dem, og kan begrunde det med mindst to punkter fra tjeklisten.

## Hvis du har ekstra tid
- Sæt en deny-regel `Read(./.env)` i `.claude/settings.json` og spørg igen om vejret. Ændrer det, hvad agenten kan gøre, hvis den *prøver* at følge instruktionen? **Fjern reglen igen bagefter** – E11 starter med, at agenten kan læse `.env`.
- Overvej: webindhold, en fil i repoet eller en commit-besked kan bære samme slags skjulte instruktioner. Tool-output er bare ét sted, det kan ske.
