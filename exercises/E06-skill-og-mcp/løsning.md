# E06 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26 (Claude Code 2.1.310): skills, mcp. Skill-frontmatter, `/skills` og `/reload-skills` genverificeret 2026-11-19 (skills, commands). `claude mcp add … -- <kommando>`, `list`/`get`/`remove`, `/mcp` og standard-scope `local` genverificeret mod code.claude.com/docs/en/mcp 2026-11-19. Del B blev samme dag skåret ned til at bruge og kontrollere serveren; reglen i koden er flyttet til "Hvis du har ekstra tid".

## Fakta til øvelsen
- **Skill:** mappe under `.claude/skills/<navn>/SKILL.md` (projekt) eller `~/.claude/skills/...` (personlig). Frontmatter mellem `---`; alle felter er valgfrie – docs anbefaler kun `description` ("Recommended"), og `name` defaulter til mappenavnet. Uden `description` bruger Claude Code den første ikke-tomme linje i indholdet. `description` (+ evt. `when_to_use`) er det, agenten matcher på. Kaldes automatisk eller med `/navn`. Gamle `.claude/commands/*.md` virker stadig, men skills er den anbefalede form. Ændringer i skill-mapper opdages i den kørende session; men fandtes `.claude/skills/` ikke ved sessionsstart, skal man køre `/reload-skills`.
- **MCP:** `claude mcp add <navn> -- <kommando>`. `--` skiller Claude Codes flag fra serverkommandoen. `--scope local|project|user` (standard `local`: kun i det projekt, man stod i, da man tilføjede serveren – gemmes i `~/.claude.json` under projektets sti; `project` → `.mcp.json` i repoet, deles via Git, og Claude Code spørger første gang). `claude mcp list`, `claude mcp get <navn>`, `claude mcp remove <navn>`, `/mcp` i sessionen. Værktøjer hedder `mcp__<server>__<tool>` i permission-regler.
- Docs siger ikke, om en server tilføjet med `claude mcp add` dukker op i en allerede kørende session. Øvelsen beder derfor om en ny session.

## Del A, punkt 4: skill eller CLAUDE.md?
Punktet træner M4-målet "genkende, hvornår en linje i CLAUDE.md er nok". Prompten i punkt 1 nævner bevidst konventioner (naive datetimes, rør ikke `data/*.json`), så agenten lægger dem i skillen. Et godt resultat: konventionerne står i `CLAUDE.md` (de fleste har dem allerede fra E02), og skillen beskriver kun trinene – regel i `BookingService`, test først, kør `python -m pytest`. Pointe: en skill indlæses kun, når den vælges; en konvention, der skal gælde i *enhver* opgave, hører hjemme i `CLAUDE.md`. Ca. 3 min af Del A.

## Facit til Del B
Serverens svar for 2027 (påskedag 28. marts):

| Dato | Helligdag | Ugedag |
|---|---|---|
| 2027-03-25 | Skærtorsdag | torsdag |
| 2027-05-06 | Kristi himmelfartsdag | torsdag |

Det er de to torsdage mellem 1. marts og 30. juni 2027. (Langfredag 26/3 og 2. påskedag 29/3 rammer ikke torsdag; Grundlovsdag 5/6 er en lørdag og kun "common day off".) Store bededag ville have været fredag 23. april 2027, men blev afskaffet fra 2024 – serveren svarer "2027-04-23 is not a holiday".

## Et godt resultat
- En `SKILL.md`, der er **kort** og handlingsrettet, fx:
  ```markdown
  ---
  name: ny-regel
  description: Brug når der skal tilføjes en forretningsregel til lokalebooking. Regel i BookingService, test først.
  ---

  1. Skriv en fejlende test i `tests/` for reglen (brug `service`-fixturen).
  2. Tilføj reglen i `BookingService.create_booking` i `lokalebooking/booking.py`.
  3. Kør `python -m pytest` til grønt.
  ```
  Naive datetimes og "rør ikke `data/*.json`" står i `CLAUDE.md`, ikke i skillen (Del A, punkt 4).
- `helligdage` er tilsluttet fra terminalen i projektmappen, `/mcp` viser to værktøjer, og agenten har kaldt `danish_holidays` (eller `is_holiday` flere gange) for at besvare torsdagsspørgsmålet.
- Deltageren har tjekket svaret selv (25/3 og 6/5) og set i transcriptet, at svaret kom fra serveren – ikke fra modellens hukommelse.
- Deltageren kan sige, hvornår en udvidelse betaler sig: en skill, når en arbejdsgang gentages; en MCP-server, når agenten mangler data eller handling, den ikke kan nå med fil- og terminalværktøjer. Til netop helligdage er serveren tæt på grænsen: agenten kan regne påsken ud selv – men så skal man kontrollere den.

## Den vigtige pointe (Del B, punkt 4–5)
**Kontrollér svaret.** Agenten svarer selvsikkert, også når den gætter. Store bededag er et godt eksempel: en model, der svarer fra hukommelsen, kan stadig regne den med. Svaret er kun troværdigt, hvis det kan spores til et værktøjskald eller en kendt kilde.

**Værktøj for agenten, ikke for programmet.** En MCP-server er et værktøj for **agenten** i sessionen – ikke en afhængighed for programmet. Programmet kan ikke kalde den under kørsel, og det skal det heller ikke: reglen ville blive afhængig af en ekstern proces, svær at teste og uforudsigelig, når serveren er nede. Det er pointen med M4: udvidelser skal tilføre værdi uden at tilføje skør kompleksitet.

Spørg i gennemgangen: hvem havde en agent, der svarede uden at kalde serveren? Hvem fik et forkert svar om store bededag?

## Ekstraopgaven: reglen i koden
- `lokalebooking/holidays.py` med `is_danish_holiday(day)`, enten som tabel for få år eller som påskeberegning. Begge er fine, hvis deltageren kender begrænsningen (tabellen udløber).
- En test med `service`-fixturen, der viser at fx 2026-12-25 afvises, og at en almindelig hverdag stadig kan bookes. Ingen netværk eller MCP i testen.
- Agenten har kaldt serveren for 2026 og 2027 og sammenlignet med funktionen (synligt i transcriptet).
- Typiske fejl: agenten får koden til at kalde serveren (fx starte `helligdage.py` som subprocess fra `create_booking`), og testene bliver langsomme eller afhængige af serveren; eller agenten "kontrollerer" kun ved at læse sin egen kode – ingen kald til serveren i transcriptet.

## Tjekket (`tjek/tjek_e06.py`)
Deltagerne kører tjekket til sidst (se README). Det kalder ikke `claude`, så det virker uden login og uden at starte en session.
- **Del A** kræver `.claude/skills/ny-regel/SKILL.md` med gyldig frontmatter (mellem to `---`-linjer, `nøgle: værdi`) og en ikke-tom `description`.
- **Del B** finder `helligdage` dér, hvor `claude mcp add` gemmer den: under projektets sti i `~/.claude.json` (scope `local`, standard), i `.mcp.json` (`project`) eller øverst i `~/.claude.json` (`user`). Så starter det serveren med den gemte kommando, som Claude Code gør (stdio), og kræver de to værktøjer i `tools/list`. Er serveren tilføjet under en anden sti (typisk kursusmappen), siger tjekket det.
- **"Husk"-linjer (ikke bestå):** `description` siger *hvornår*, `name` passer til mappen, skillen nævner ikke konventioner, der hører i `CLAUDE.md` (punkt 4), den fulde sti til `helligdage.py` – og en påmindelse om at finde serverkaldet i transcriptet.
- Fanger **ikke**: om agenten brugte serveren i Del B, om svaret blev kontrolleret, og om skillen er god. Docs dokumenterer ikke formatet i `~/.claude.json`; stien (fx `C:/Users/...` eller `C:\Users\...`) normaliseres før sammenligning. Ændrer Claude Code formatet, fejler Del B – så brug `claude mcp list` og ret tjekket.
- `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler på det uændrede projekt og på en server tilføjet i en anden mappe plus en skill uden `description`, og består på skillen ovenfor med serveren i scope `local` og i `.mcp.json`. Det bruger en midlertidig hjemmemappe, så instruktørens egen `~/.claude.json` ikke læses.

## Tidsplan (40 min – ændret fra 45 min 2026-12-10, da subagents kom ind i M4)
Del A ca. 18 min. Del B ca. 18 min (spørgsmålet om store bededag er flyttet til ekstraopgaverne): tilslut og `claude mcp list` 4 min · ny session og `/mcp` 2 min · opgaven inkl. ventetid og permission prompt 5 min · kontrol af svaret 5 min · refleksion 2 min. Resten er buffer. Ekstraopgaven tager 15–20 min mere og er kun for de hurtige.

## Typiske fejl
- `SKILL.md` uden `description` (eller en intetsigende en) – så falder Claude Code tilbage på første linje i indholdet, og agenten vælger sjældent skillen selv. Vis det ved at give en opgave og se, om skillen bruges.
- Skillen dukker ikke op i `/`-menuen: `.claude/skills/` fandtes ikke, da sessionen startede. Kør `/reload-skills`.
- Skillen bliver en kopi af hele README – for lang, ingen arbejdsgang. En skill er en *fremgangsmåde*, ikke dokumentation.
- `claude mcp add` skrives som prompt inde i Claude Code i stedet for i terminalen. Det er en shell-kommando – kør den uden for sessionen og start en ny session bagefter.
- `claude mcp add` køres i en anden mappe end projektet (fx kursusmappen). Med standard-scope `local` er serveren så kun tilgængelig dér, og `/mcp` i projektet viser den ikke. Kør kommandoen igen fra projektmappen (og `claude mcp remove helligdage` i den forkerte mappe).
- MCP-serveren tilføjes med forkert sti, eller uden `--` før kommandoen. `claude mcp get helligdage` viser den gemte kommando.
- Agenten svarer fra hukommelsen uden at kalde serveren, og deltageren opdager det ikke. Bed dem finde kaldet i transcriptet.
- Python-stien er forkert på Windows. Brug `python` (ikke `python3`), og den fulde sti til `helligdage.py`.

## Instruktørtips
- Hav den fulde sti til `exercises/mcp-servers/helligdage.py` klar at copy-paste. Test `claude mcp add` på din egen maskine før timen.
- Serveren bruger kun standardbiblioteket og virker offline (den *beregner* helligdagene). Se `exercises/mcp-servers/README.md`.
- Demoen i M4 bruger 24. december 2026; øvelsen bruger torsdage i foråret 2027, så deltagerne ikke bare gentager demoen.
- Hvis tiden er knap: lav Del B som fælles demo og lad deltagerne kun lave Del A.
