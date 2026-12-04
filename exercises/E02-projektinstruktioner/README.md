# E02 – Skriv projektinstruktioner

**Modul:** M2 · **Niveau:** 1 af 1 · **Tid:** 40 min · **Forudsætninger:** E01

## Formål
Du oplever forskellen på en agent, der kun har koden at gå ud fra, og en agent med gode projektinstruktioner – og du lærer at skrive instruktioner, der er korte nok til at blive fulgt.

## Opgave
1. Start en **ny** session i dit lokalebooking-projekt i manual mode, så du ser hvad agenten vil: `claude --permission-mode default` (eller `/clear` i en kørende session, der allerede står i manual).
   Kør `/memory` og slå **auto memory** fra for øvelsen. Ellers kan agenten gemme, hvad den lærte i første forsøg, og så bliver andet forsøg bedre af andre grunde end din `CLAUDE.md`. (Indstillingen gælder alle dine projekter – slå den til igen i punkt 9.)
2. Giv agenten denne opgave uden yderligere forklaring:
   *"Tilføj en kommando `free`, der viser hvilke lokaler der er ledige resten af dagen i dag."*
3. Lad den arbejde, men noter undervejs:
   - Hvad spørger den om, eller hvad gætter den på?
   - Hvordan håndterer den tid og tidszone?
   - Hvilke åbningstider bruger den, og hvor har den dem fra? (Søg selv efter "office hours" i projektet.)
   - Hvordan kører den tests?
   - Rører den ved `data/*.json`?

   Når du har dine noter, så rul ændringen tilbage: `git restore .` og `git clean -n` (tjek listen) efterfulgt af `git clean -f`, hvis listen kun indeholder filer agenten har lavet.
4. Kør `/init` og lad Claude Code foreslå en `CLAUDE.md`. Læs forslaget kritisk.
5. Redigér `CLAUDE.md`, så den er **kort** (højst ca. 60 linjer) og indeholder det, agenten ikke selv kan se i koden. Reglerne står ikke samlet nogen steder i koden (noget kan man regne ud af `booking.py` og `timeutil.py`, andet slet ikke), så her er dem – produktejerens regler for lokalebooking:
   - Alle tider er lokal kontortid som *naive* `datetime` uden tidszone (se `timeutil.py`).
   - Lokaler kan kun bookes på hverdage mellem 07:00 og 18:00 (konstanterne i `booking.py`).
   - Reglerne i `BookingService` (`booking.py`) gælder altid. `lokalebooking/legacy/` bruges kun af Outlook-importen, og dens regler (kontortid 08:00–17:00, intet kapacitetstjek) er forældede – de må aldrig genbruges.
   - `data/*.json` redigeres aldrig i hånden, og man afprøver ikke noget ved at køre `book` eller `cancel` mod dem – man skriver en test.
   - Testene køres med `python -m pytest` (ikke `pytest`), med `.venv` aktiveret.

   Din `CLAUDE.md` skal mindst indeholde:
   - Hvordan man kører CLI'en og testene
   - Regler for tid (tidszone, åbningstider, hverdage)
   - Hvad agenten ikke må gøre (fx redigere data-filerne i hånden)
   - Hvilke regler der gælder, når to steder i koden siger noget forskelligt (`legacy/` mod `booking.py`)

   Skriv dem i dine egne ord og så kort som muligt – listen ovenfor er råmaterialet, ikke facit.
6. Valgfrit: Flyt indholdet til `AGENTS.md`, og lad `CLAUDE.md` kun indeholde linjen `@AGENTS.md`. Så kan andre agent-værktøjer bruge de samme instruktioner. (Claude Code læser kun `AGENTS.md` af sig selv, når der ikke findes en `CLAUDE.md` – derfor importen.)
7. Kør `/clear` og giv **præcis samme opgave** som i punkt 2. Sammenlign med dine noter.
8. Se din `CLAUDE.md` igennem med sidemanden (ca. 3 min): Hvilken linje skal *altid* overholdes og burde derfor være et hook eller en deny-regel (Modul 5 og 6)? Hvilken linje forklarer noget forvirrende i koden (fx `legacy/`), som det ville være bedre at rette eller dokumentere i koden, så linjen bliver overflødig? Hvad ville gå i en regel i `.claude/rules/` i stedet?
9. Commit `CLAUDE.md` (og evt. `AGENTS.md`) – men ikke `free`-kommandoen, medmindre den er god. Slå auto memory til igen i `/memory`.

## Når du er færdig
- Der ligger en `CLAUDE.md` i roden af projektet på højst ca. 60 linjer.
- Den indeholder testkommandoen og reglen om åbningstider/hverdage.
- Du har peget på mindst én linje, der hellere skulle være et hook, en deny-regel eller en rettelse i koden.
- Du kan pege på mindst én konkret ting, agenten gjorde bedre (eller spurgte mindre om) i andet forsøg – og forklare, hvorfor det skyldtes din `CLAUDE.md`. Én kørsel er ikke et bevis: agenten er ikke deterministisk.

## Hvis du har ekstra tid
- Kør `/memory` og `/context` og se, hvilke instruktionsfiler der er indlæst i sessionen, og hvor meget af kontekstvinduet de fylder.
- Flyt det, der kun gælder testene, fra `CLAUDE.md` til `.claude/rules/tests.md` med `paths:` sat til `"tests/**/*.py"` i frontmatter. Start en ny session, bed agenten læse en testfil, og se om den kender reglen. Hvad sker der, hvis den aldrig rører en testfil?
- Prøv at lægge en personlig præference (fx "svar på dansk") i din bruger-CLAUDE.md i stedet for projektets, og overvej hvorfor den hører hjemme dér.
