# E01 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26.

## Et godt resultat
- Forklaringen i punkt 7 nævner lagene (`cli.py` → `BookingService` i `booking.py` → `Storage`), de øvrige moduler (rapporter, kalendereksport, forplejning, medarbejderregister) og `legacy/`-importen, og at testene køres med `python -m pytest`. Bedre endnu, hvis agenten har fundet `docs/architecture.md`.
- `cli.py` har fået `--min-capacity` på `rooms`-subparseren (`type=int`), og filtreringen ligger enten i CLI'en eller som en parameter til `BookingService.list_rooms(min_capacity=...)`. Det sidste er at foretrække, fordi det kan testes uden at gå gennem argparse, og det følger mønstret fra det eksisterende `--building`-filter. Lagde agenten mærke til det mønster?
- En test i `tests/test_booking.py`, fx at `list_rooms(min_capacity=5)` kun returnerer `Large` i test-fixturen.
- Punkt 12 (agent-loopet): forstå = den læste `cli.py`, `booking.py` og testene; handle = den redigerede og skrev testen;
  kontrollere = den kørte `python -m pytest` og læste outputtet. Kørte den ikke testene selv, er det præcis pointen:
  uden kontrol stopper loopet, når agenten *tror*, den er færdig (fører til M5's feedback-loops).
- Forventet output af `python -m lokalebooking rooms --min-capacity 8`:
  ```
  amalienborg    Amalienborg      8 seats  whiteboard
  kronborg       Kronborg        12 seats  screen, video
  rosenborg      Rosenborg       20 seats  screen, video, whiteboard
  ```
  Bemærk: "mindst 8" betyder `>=`. Hvis Amalienborg mangler, har agenten brugt `>` – en god anledning til at tale om præcise krav (M3).

## Typiske fejl
- Agenten ændrer `data/*.json` som en del af "afprøvningen" (fx ved at oprette en booking). Vis `git status` – det er en god indgang til M2 (instruktioner) og T1 (fortryd).
- Deltagere accepterer alle permission prompts uden at læse dem. Stop op og spørg: "Hvad var det, du lige gav lov til?"
- Agenten forsøger at køre `pytest` direkte i stedet for `python -m pytest`, og det fejler, fordi `pytest` ikke er på PATH (især på Windows).
- **Installation (del A):**
  - Terminalen er åbnet som "Windows PowerShell" (5.1) i stedet for "PowerShell" (7). `$PSVersionTable.PSVersion` afslører det.
  - `claude` findes ikke lige efter installationen: terminalen er ikke genstartet (PATH). Hjælper en ny terminal ikke,
    og `Test-Path "$env:USERPROFILE\.local\bin\claude.exe"` giver `True`, så står `%USERPROFILE%\.local\bin` ikke på
    bruger-PATH (installeren ændrer den ikke, men skriver *Setup notes*). Kør PATH-linjerne i punkt 3 og åbn en ny
    terminal. Står `claude` stadig ikke i `$env:PATH -split ';'`, så kører terminalen inde i en editor, der skal
    lukkes og åbnes igen.
  - `'irm' is not recognized`: deltageren står i CMD, ikke PowerShell.
  - Claude Code åbner login i browseren i stedet for at bruge nøglen: `apiKeyHelper` mangler i `$env:USERPROFILE\.claude\settings.json`, eller maskinen er ikke klargjort (se `instructor/opsaetning.md`, "API-nøgler", trin 3).
  - *"Your apiKeyHelper script is failing"*: `C:\Kursus\SU-622\.env` mangler eller har stadig pladsholderen. `/status` viser hjælperens fejlbesked; ret `.env` uden at vise nøglen på skærmen.
  - Fejl 401: nøglen er udløbet eller forkert – eller en gammel `ANTHROPIC_API_KEY` er sat og vinder over `apiKeyHelper` (`Get-ChildItem Env:ANTHROPIC*`). Udløbne nøgler kan ikke genaktiveres – opret en ny og skriv den i `C:\Kursus\SU-622\.env`.
  - Firma-proxy eller antivirus blokerer installeren eller login – se `instructor/opsaetning.md`, "Hvis installationen fejler".
- `No module named pytest`: deltageren har sprunget det virtuelle environment over, eller står i en ny terminal, hvor det ikke er aktiveret.
  Kør `.venv\Scripts\Activate.ps1` i projektmappen (prompten viser `(.venv)`); mangler `.venv`, så lav det og kør
  `python -m pip install -r requirements-dev.txt` (punkt 5). Startes `claude` fra en terminal uden aktiveret environment,
  kører agentens `python -m pytest` mod det globale Python og fejler på samme måde.
- `git commit` fejler med "Please tell me who you are": `user.name`/`user.email` er ikke sat på maskinen (se punkt 5).
- Deltageren starter med `claude` uden `--permission-mode default` og ser ingen permission prompts, fordi standarden i nyere versioner er auto mode. Skift til Manual med Shift+Tab.
- VS Code-udvidelsen lægger ikke `claude` på PATH. CLI'en skal installeres separat.

## Instruktørtips
- Del A tager ca. 10 min. Gå rundt i den fase – det er her, deltagere går i stå. Er nogen stadig ikke kørende efter 15 min, så sæt dem sammen med en sidemand og løs det i pausen.
- Brug punkt 7 til at vise, at agenten **læser** sig til forståelse: den kender ikke projektet på forhånd.
- Plan mode i punkt 8 er en forsmag på M3. Hold det kort.
- Hvis nogen er færdige tidligt, så lad dem sammenligne svaret fra punkt 7 med `README.md`: hvad fandt agenten, som ikke står i README?
