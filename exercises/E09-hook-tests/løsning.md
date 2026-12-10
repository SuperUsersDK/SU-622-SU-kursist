# E09 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs (hooks) 2026-10-26 og afprøvet med Claude Code 2.1.310 på Windows i både Git Bash og PowerShell. Struktur, matcher-syntaks, `/hooks` (read-only browser), file watcher og `PostToolUse`-input genverificeret mod code.claude.com/docs/en/hooks 2026-11-19. Omskrevet samme dag: deltagerne skriver selv `settings.json` ud fra en specifikation og docs i stedet for at kopiere den færdige fil.

## Fakta til øvelsen
- Struktur i `settings.json`: `hooks` → `<Event>` → liste af `{matcher, hooks:[{type:"command", command}]}` (docs: hændelse → matcher-gruppe → hook handlers).
- Matcher: `"Edit|Write"` er en liste af eksakte værktøjsnavne (kun bogstaver, tal, `_`, `-`, mellemrum, `,` og `|`). Andre tegn gør matcheren til et regulært udtryk (fx `Edit.*` rammer også `NotebookEdit`). Tom, `"*"` eller udeladt = alle.
- Stdin-JSON: `tool_name`, `tool_input` (for filværktøjer `tool_input.file_path`), `tool_response`, `cwd`, `hook_event_name` m.fl. `file_path` ligger **under** `tool_input`.
- **Exit-koder** (docs, "Exit code output"):
  - `0`: Agenten ser intet fra et `PostToolUse`-hook.
  - `2`: For `PostToolUse` vises stderr for agenten. Ikke blokerende: ændringen er sket.
  - Alt andet (fx pytests `1`): ikke-blokerende fejl. Brugeren får en notits om hook-fejlen med stderr-tekst; agenten får ikke testoutputtet.
- `${CLAUDE_PROJECT_DIR}` erstattes af Claude Code før kommandoen køres, så samme kommando virker i Git Bash og PowerShell. Docs anbefaler dobbelte anførselstegn om pladsholderen i shell-form – derfor `\"` i JSON.
- Command-hooks kører i Git Bash på Windows, eller i PowerShell, hvis Git Bash mangler (`shell`-feltet kan sættes til `"powershell"`).
- `/hooks` er en read-only browser over de konfigurerede hooks pr. kilde (user/project/local/plugin). Man redigerer i filen, ikke i menuen.
- Docs: direkte ændringer af hooks i settings-filer "normally picked up automatically by the file watcher". Øvelsen beder alligevel om en ny session – det er det sikre valg.
- Et `PostToolUse`-hook på `Edit|Write` kører ikke, når en fil ændres af en `Bash`-kommando eller en proces uden for Claude Code (docs nævner `FileChanged` til det).

## Afprøvet (2026-10-26, Claude Code 2.1.310, Windows)
Samme opgave ("sortér omvendt, kør ikke testene selv") med to hooks:

| Hook-kommando | Agentens svar |
|---|---|
| `cd "$CLAUDE_PROJECT_DIR" && python -m pytest -q` | "NO HOOK FEEDBACK" – testen var rød, men agenten fik intet at vide |
| `python "${CLAUDE_PROJECT_DIR}/.claude/hooks/run_tests.py"` | Citerede `PostToolUse:Edit hook blocking error … test_list_rooms_sorted_by_name` og foreslog at rette testen |

Scriptet virkede både med Git Bash (standard) og med `"shell": "powershell"`.

Med det større øvelsesprojekt (fra 2026-11) fejler to tests ved omvendt sortering: `test_list_rooms_sorted_by_name` og `test_rooms` i `test_cli.py`. Hele testsuiten tager under et sekund, så hooket forsinker ikke agenten mærkbart.

## Den færdige konfiguration
`.claude/settings.json` (står også som sidste hint i README):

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

Variationer, der også er gode: `"Write|Edit"`, `"Edit,Write"`, et ekstra `"timeout"` (sekunder), eller at hooket er tilføjet til en eksisterende `settings.json` med `permissions`. Det afgørende er tre niveauer, `"type": "command"` og en matcher, der kun rammer de to værktøjer.

## Et godt resultat
- Deltageren har læst `run_tests.py` og kan svare på de tre spørgsmål i trin 1: kører kun ved `.py`-filer, sender slutningen af pytest-output på stderr, exit `2` ved røde tests.
- Deltageren har slået formatet op i docs og skrevet `.claude/settings.json` selv. `python -m json.tool` er ren, og `/hooks` viser hooket under *project*.
- En grøn ændring giver ingen støj. En ændring, der bryder en test, får agenten til selv at melde fejlen.
- Deltageren kan forklare exit-koderne: hooket kører altid, men det er exit `2` + stderr, der lukker feedback-loopet til agenten.

## Tjekket (`tjek/tjek_e09.py`)
Deltagerne kører tjekket til sidst (se README), med `.venv` aktiveret, fordi hook-kommandoen kalder `python`.
- **Del 1** kræver `.claude/hooks/run_tests.py` og en gyldig `.claude/settings.json` med `hooks` → `PostToolUse` → en gruppe, hvis matcher rammer præcis `Edit` og `Write` (efter docs' regel: kun bogstaver, `|` og `,` = eksakte navne; ellers et regulært udtryk, som ikke må ramme fx `NotebookEdit` eller `Bash`), og en handler med `"type": "command"`, der kører `run_tests.py`. Ligger hooket i `settings.local.json` eller `~/.claude/settings.json`, siger tjekket det.
- **Del 2** kører deltagerens egen kommando i en midlertidig kopi af projektet, som Claude Code gør: `${CLAUDE_PROJECT_DIR}` erstattes, en `PostToolUse`-hændelse for `Edit` af `booking.py` sendes på stdin, og kommandoen køres i Git Bash (Windows) eller bash. Med en plantet rød test skal exit-koden være `2`, og testens navn skal stå på stderr; uden den skal exit-koden være `0`. Pytest direkte i hooket giver exit `1` og en fejl med forklaringen.
- **"Husk"-linjer (ikke bestå):** `${CLAUDE_PROJECT_DIR}` i kommandoen og `.claude/` committet.
- Fanger **ikke**: om `/hooks` faktisk viser hooket i deltagerens version, og om agenten reagerede på fejlen (trin 6). Shell-valget efterligner Claude Code, men er ikke Claude Code – `"shell": "powershell"` køres med `pwsh`.
- `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler på det uændrede projekt, på pytest direkte i hooket og på forkert indlejring med `"edit|write"`, og består på konfigurationen ovenfor.

## Tidsplan (25 min)
Læs og kopiér scriptet 4 min · docs og skriv konfigurationen 8 min · ny session og `/hooks` 2 min · grøn og rød ændring inkl. ventetid 8 min · fortryd 1 min. Deltagere, der sidder fast med formatet efter ca. 10 min, skal bruge hintene – ellers når de ikke demonstrationen, som er øvelsens pointe.

## Typiske fejl
- **pytest direkte i hooket.** Det ser ud til at virke (testene kører), men agenten hører aldrig om de røde tests. Det er øvelsens vigtigste pointe – lad gerne en deltager vise det (første ekstraopgave).
- **Forkert indlejring:** `matcher` og `command` på samme niveau, eller `hooks`-listen inde i hændelsen mangler (`"PostToolUse": [{ "matcher": ..., "type": ..., "command": ... }]`). Filen er gyldig JSON, men hooket kører ikke. `/hooks` afslører det.
- **Matcher med forkerte navne:** `"edit|write"` (små bogstaver) eller `"Edit*"`. Værktøjsnavnene er eksakte, og tegn som `*` gør matcheren til et regulært udtryk.
- JSON-syntaksfejl i `settings.json` (komma, `"` i `command`, der ikke er escapet). Hooket indlæses ikke; `/hooks` viser det ikke. `python -m json.tool` finder fejlen.
- Filen lægges i `sample-project`-mappen i kursusrepoet eller i `~/.claude/` i stedet for i deltagerens projekt (`$HOME\lokalebooking\.claude\`). Så står hooket under *user* eller slet ikke.
- Deltageren beder agenten skrive konfigurationen og godkender uden at læse den. Det er ikke forbudt, men så skal de kunne forklare hver linje – det er øvelsen.
- Agenten "retter" hooket eller slår det fra, når det melder fejl. Det er en diskussion værd: hooks i projektets `.claude/` kan agenten selv redigere (det beder om lov – `.claude` er en beskyttet sti). Organisationen kan låse hooks med `allowManagedHooksOnly` (T4).
- Deltageren læser ikke scriptet før brug. Mind om: et hook kører kode på din maskine – læs det, som du ville læse et plugin (M4/T3).

## Ekstraopgaverne
- Pytest direkte: agenten melder ikke fejlen (se "Afprøvet"). Brugeren ser højst en notits.
- Beskyt `data/*.json`: et `PreToolUse`-hook på `Edit|Write`, der afslutter med exit `2`, når `tool_input.file_path` peger ind i `data/`, blokerer ændringen. (En `deny`-regel `Edit(./data/**)` gør det samme uden kode – nævn det som det simpleste svar.)
- Ændring via `Bash`: hooket kører ikke. Matcheren `Edit|Write` ser kun de to værktøjer; docs peger på `FileChanged` eller en bredere matcher med `git status --porcelain`.

## Instruktørtips
- Øvelsen kører kun **tests** – ingen linter. Øvelsesprojektet bruger kun standardbiblioteket og pytest og har ingen linter. Nævn gerne, at en linter eller formatter kobles på samme måde (M5-slides).
- M5-sliden "Et hook der kører testene" viser med vilje kun skelettet (`"hooks"` → `"PostToolUse"` og kommandoen). Matcher, `type` og indlejringen slår deltagerne selv op i docs, så de ved, hvor de slår op næste gang. Hint 4 i README har den færdige fil – peg på den efter ca. 10 min.
- Hav stien til `run_tests.py` klar at kopiere. Test øvelsen på en kursusmaskine før timen.
- Lav "bryd en test"-delen som fælles demo på storskærm, hvis holdet er bagud – det er dér, aha-oplevelsen ligger.
