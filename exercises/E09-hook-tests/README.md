# E09 – Lav et hook, der kører tests

**Modul:** M5 · **Niveau:** 2 af 3 · **Tid:** 25 min · **Forudsætninger:** E01 (helst E08)

## Formål
Du laver et **hook**: et deterministisk check, der kører *uden om* agenten. Hvor en instruktion kan ignoreres, kører et hook altid. Her kører testene automatisk, hver gang agenten har rettet en Python-fil, og agenten får besked, hvis den brød noget. Du kobler det sammen med E08: testene bliver den feedback, agenten får – uden at nogen beder om det.

## Baggrund
Exit-koden fra et `PostToolUse`-hook afgør, hvem der hører om resultatet:

| Exit-kode | Hvad sker der |
|---|---|
| `0` | Intet vises for agenten |
| `2` | stderr vises for agenten (ændringen er allerede sket) |
| alt andet | Kun en kort notits til dig – agenten får **ikke** besked |

`python -m pytest` afslutter med `1`, når en test fejler. Lægger du pytest direkte i hooket, ser agenten derfor aldrig de røde tests. Derfor får du et lille script, `run_tests.py`, der oversætter "test fejlede" til exit `2`. Konfigurationen skriver du selv.

**Spring ind:** nåede du ikke E08, eller er projektet rodet? E09 bruger kun projektets egne tests, så projektet, som det var i E01, er nok. Start på en ny gren fra udgangspunktet: `git stash -u` og `git switch -c e09 start`. Bliv på grenen resten af dagen – E11 bygger videre på din `.claude/settings.json`.

## Specifikation
Hooket skal:
- køre, **efter** agenten har brugt værktøjet `Edit` eller `Write` – ikke ved andre værktøjer,
- køre kommandoen `python "${CLAUDE_PROJECT_DIR}/.claude/hooks/run_tests.py"` (Claude Code erstatter selv `${CLAUDE_PROJECT_DIR}` med projektets rod, så samme linje virker på Windows, macOS og Linux),
- ligge i projektets `.claude/settings.json`, så holdet kan få det med via Git.

## Opgave
1. **Læs scriptet først.** Et hook kører kode på din maskine, hver gang det udløses. Åbn `run_tests.py` i denne mappe, og find svar på: Hvornår kører det testene? Hvad sender det til agenten? Hvilken exit-kode giver en rød test? Kopiér det derefter til dit projekt (stå i projektmappen):

   PowerShell:
   ```powershell
   New-Item -ItemType Directory -Force .claude/hooks
   Copy-Item C:\Kursus\SU-622\exercises/E09-hook-tests/run_tests.py .claude/hooks/
   ```
   macOS/Linux:
   ```bash
   mkdir -p .claude/hooks
   cp <kursusmappe>/exercises/E09-hook-tests/run_tests.py .claude/hooks/
   ```
2. **Slå formatet op, før du skriver noget:** https://code.claude.com/docs/en/hooks. Find ud af:
   - hvordan hændelse, matcher og selve kommandoen er indlejret i hinanden under `"hooks"`,
   - hvad `type` skal være for et hook, der kører en kommando,
   - hvordan en matcher skrives, så den rammer to bestemte værktøjer.
3. **Skriv konfigurationen selv** i `.claude/settings.json` ud fra specifikationen (opret filen, eller udvid den, hvis den findes). Tjek at filen er gyldig JSON:
   ```
   python -m json.tool .claude/settings.json
   ```
   Pas på anførselstegnene i kommandoen: inde i en JSON-streng skal `"` skrives som `\"`.
4. Start en ny session i manual mode (`claude --permission-mode default`), og kør `/hooks`. Dit hook skal stå der under `PostToolUse` med kilden *project*. Står det der ikke, så se "Hvis du sidder fast".
5. Bed agenten om en ændring, der **ikke** bryder noget, fx *"omdøb variablen `clashes` til `conflicts_found` i booking.py"*. Hooket kører testene, de er grønne, og agenten hører intet – sådan skal det være.
6. Bed nu agenten om en ændring, der bryder en test, **uden** at den selv må køre testene:
   *"Lad `list_rooms` sortere lokalerne omvendt alfabetisk. Kør ikke testene selv."*
   Agenten får pytest-fejlen fra hooket og fortæller dig, at testene fejler (fx `test_list_rooms_sorted_by_name` og `test_rooms` i `test_cli.py` – flere, hvis du selv har skrevet tests om sorteringen) – uden at du har sagt noget.
7. Fortryd agentens ændringer med `git restore lokalebooking tests` (så rører du ikke din nye `.claude/` – og en test, agenten måske har "rettet", kommer tilbage) eller `/rewind`. Commit så `.claude/` – sådan deler du hooket med holdet, og E10 og E11 bygger videre på filen:
   ```
   git add .claude
   git commit -m "Hook: kør testene efter hver ændring"
   ```

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen, med projektets `.venv` aktiveret:
  ```
  python "C:\Kursus\SU-622\exercises\E09-hook-tests\tjek\tjek_e09.py"
  # macOS/Linux: python <kursusmappe>/exercises/E09-hook-tests/tjek/tjek_e09.py
  ```
  Del 1 tjekker `.claude/settings.json` mod specifikationen. Del 2 kører din hook-kommando, som Claude Code gør, i en kopi af projektet – først med en plantet rød test, så uden – og ser på exit-koden og stderr. Dit projekt ændres ikke. Linjerne under "Husk" er gode vaner, ikke bestå/ikke bestå.
- Du har skrevet `.claude/settings.json` selv, og `/hooks` viser dit `PostToolUse`-hook under *project*.
- Når agenten bryder en test, får den besked fra hooket og nævner fejlen af sig selv.
- Du kan forklare, hvad `run_tests.py` gør, og hvorfor `python -m pytest` direkte i hooket ikke ville have virket.
- `.claude/` er committet (`git status` er ren).

## Hvis du sidder fast
Tag ét hint ad gangen.

1. **Strukturen** har tre niveauer: `"hooks"` → hændelsen (`"PostToolUse"`) → en liste af grupper med `"matcher"` og en liste `"hooks"` med selve kommandoen (`"type": "command"`, `"command": "..."`).
2. **Matcheren** for to værktøjer er `"Edit|Write"` – præcis de navne, med stort forbogstav.
3. **Hooket vises ikke i `/hooks`:** kør `python -m json.tool .claude/settings.json` – et manglende komma, en `//`-kommentar eller et anførselstegn, der ikke er escapet, gør, at filen ikke indlæses. Viser Claude Code en "Settings Error"-dialog ved start, så vælg ikke at lade Claude rette filen – ret den selv, det er øvelsen. Ligger filen i `.claude/` i projektets rod? Start en ny session.
4. **Den færdige fil:**
   ```json
   {
     "hooks": {
       "PostToolUse": [
         {
           "matcher": "Edit|Write",
           "hooks": [
             { "type": "command", "command": "python \"${CLAUDE_PROJECT_DIR}/.claude/hooks/run_tests.py\"" }
           ]
         }
       ]
     }
   }
   ```

## Hvis du har ekstra tid
- Se det selv: skift kommandoen midlertidigt ud med pytest direkte – `cd "$CLAUDE_PROJECT_DIR" && python -m pytest -q` (husk `\"` om variablen inde i JSON) – og gentag trin 6. Hvad ser agenten nu? Sæt scriptet tilbage bagefter.
- Overvej forskellen: et `PostToolUse`-hook *rapporterer* (ændringen er sket), mens et `PreToolUse`-hook kan *blokere* en handling, før den sker. Hvilket ville du bruge til at forhindre ændringer i `data/*.json`?
- Matcheren rammer `Edit` og `Write`. Hvad sker der, hvis agenten ændrer en fil med en `Bash`- eller `PowerShell`-kommando i stedet? (Find svaret i docs under `PostToolUse`.)
