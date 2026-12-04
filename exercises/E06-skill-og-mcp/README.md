# E06 – Byg en skill og tilslut en MCP-server

**Modul:** M4 · **Niveau:** 1 af 1 · **Tid:** 45 min · **Forudsætninger:** E01, E02

## Formål
Du udvider Claude Code på de to måder, der oftest er relevante: en **skill**, der pakker en arbejdsgang og nogle regler, og en **MCP-server**, der giver agenten et nyt værktøj. Du mærker, hvornår en udvidelse tilfører værdi, og hvornår den bare er mere at vedligeholde.

## Baggrund
Oplysninger om danske helligdage ligger ikke i projektet. Instruktøren stiller en lille MCP-server til rådighed, `exercises/mcp-servers/helligdage.py`, som agenten kan spørge. Den beregner helligdagene selv og virker uden net.

## Opgave

### Del A – en skill (ca. 20 min)
En skill er en mappe med en `SKILL.md`. Alle felter i frontmatter er valgfrie, men `description` anbefales: det er den, agenten bruger til at vælge skillen selv. `name` kan udelades – så bruges mappenavnet. Skillen kan også kaldes med `/navn`.

Start Claude Code i projektmappen i manual mode: `claude --permission-mode default`.

1. Bed agenten lave en skill, der pakker en af projektets arbejdsgange, fx *"tilføj en ny forretningsregel"*:
   *"Lav en skill `.claude/skills/ny-regel/SKILL.md`, der beskriver hvordan man tilføjer en forretningsregel i dette projekt: regel i `BookingService`, test først med `python -m pytest`, naive Europe/Copenhagen-datetimes, rør ikke `data/*.json`."*
2. Se resultatet. Tjek at frontmatter har en `description`, der fortæller *hvornår* skillen skal bruges. (`name: ny-regel` må gerne stå der, men er ikke nødvendigt – mappenavnet giver samme navn.)
3. Skriv `/` (eller kør `/skills`) og se, at skillen er dukket op. Fandtes mappen `.claude/skills/` ikke, da sessionen startede, så kør `/reload-skills` først. Kør den med `/ny-regel` eller lad agenten selv vælge den ud fra en opgave.
4. **Skill eller CLAUDE.md?** Læg skillen ved siden af din `CLAUDE.md` fra E02. Hvilke linjer i skillen gælder *altid*, uanset opgave (fx naive datetimes og "rør ikke `data/*.json`")? De hører hjemme i `CLAUDE.md`, som altid er indlæst – ikke i en skill, der kun indlæses, når den bliver valgt. Flyt dem, så skillen kun beskriver fremgangsmåden. Var en linje i `CLAUDE.md` nok til noget af det, du ville bruge skillen til?

### Del B – brug en MCP-server (ca. 20 min)
1. Afslut sessionen (`/exit`), eller åbn et andet terminalvindue (så aktivér `.venv` igen, se E01). `claude mcp add` er en kommando til terminalen – ikke en prompt inde i Claude Code. Stå i projektmappen (fx `$HOME\lokalebooking`): serveren gemmes som standard kun for det projekt, du står i. Brug den fulde sti til serveren (kursusmappen er forklaret i E01):
   ```
   claude mcp add helligdage -- python C:/Kursus/SU-622/exercises/mcp-servers/helligdage.py
   ```
2. Tjek at den er der:
   ```
   claude mcp list
   ```
   Start derefter en ny session (`claude --permission-mode default`), og kør `/mcp`. Serveren `helligdage` skal være forbundet og have to værktøjer: `danish_holidays` og `is_holiday`.
3. Giv agenten en konkret opgave, der kræver helligdage – uden at sige, hvilket værktøj den skal bruge:
   *"Salg vil holde et fast møde i Kronborg hver torsdag kl. 9 fra 1. marts til 30. juni 2027. Hvilke af de torsdage er danske helligdage, så vi skal finde en anden dag?"*
   Beder agenten om lov til at bruge MCP-værktøjet, så læs, hvad den vil kalde, før du godkender.
4. **Kontrollér svaret** – grønt lys fra agenten er ikke det samme som et rigtigt svar:
   - Brugte agenten faktisk serveren? Find kaldet til `helligdage` i transcriptet. Eller svarede den ud fra hukommelsen?
   - Tjek mod faste fakta: påskedag 2027 er 28. marts. Skærtorsdag ligger 3 dage før påskedag, og Kristi himmelfartsdag 39 dage efter – begge altid torsdage. Hvilke datoer giver det? Stemmer det med agentens svar?
   - Spørg bagefter: *"Er store bededag 2027 en fridag?"* (Store bededag blev afskaffet som helligdag fra 2024.) Hvad svarer agenten – og hvor har den svaret fra?
5. **Stop op:** Var serveren besværet værd til den her opgave? Og læg mærke til, at MCP-serveren er et værktøj for *agenten*, mens den arbejder i sessionen. Dit program kan ikke kalde den, når det kører. Skulle bookingsystemet selv afvise helligdage, skulle reglen bruge en funktion i projektet – se "Hvis du har ekstra tid".

## Når du er færdig
- Der findes en `.claude/skills/ny-regel/SKILL.md` med gyldig frontmatter og en `description`, der siger, hvornår skillen skal bruges.
- Skillen beskriver en fremgangsmåde; de konventioner, der altid gælder, står i `CLAUDE.md`.
- `claude mcp list` viser `helligdage`, og `/mcp` viser dens to værktøjer.
- Agenten har brugt et af serverens værktøjer til at besvare opgaven i Del B, og du har kontrolleret svaret mod de faste fakta.
- Du kan forklare forskellen på et værktøj, agenten bruger, mens den arbejder, og kode, dit program kører.

## Hvis du har ekstra tid
- **Reglen i koden.** Produktejeren vil have, at lokaler ikke kan bookes på danske helligdage. Lad agenten bruge **både** skillen og serveren:
  *"Brug ny-regel-skillen: tilføj en regel om, at en booking ikke må ligge på en dansk helligdag. Læg helligdagene i projektet som en funktion `is_danish_holiday(day)` i `lokalebooking/holidays.py` – koden må ikke kalde MCP-serveren. Skriv testen først. Brug bagefter helligdage-serveren til at kontrollere, at funktionen giver de samme helligdage for 2026 og 2027."*
  Kør `python -m pytest`, og reviewer diffen: kalder koden noget eksternt? Sammenlignede agenten faktisk med serveren (find kaldene i transcriptet)? Commit, hvis reglen og testen er gode.
- Valgte agenten en tabel med datoer eller en beregning (påske styrer de fleste helligdage)? Hvad sker der i 2028 med hver af dem?
- Hvornår ville det give mening, at programmet selv hentede data udefra? Hvad skal der så til – i koden og i testene?
- Fjern serveren igen med `claude mcp remove helligdage`, og se at `/mcp` afspejler det i en ny session.
