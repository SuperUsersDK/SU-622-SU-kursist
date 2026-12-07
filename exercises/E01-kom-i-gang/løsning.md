# E01 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26. Login med single sign-on (del A, punkt 4) er gennemgået mod code.claude.com/docs/en/authentication og /costs 2026-12-07, men ikke afprøvet med en rigtig SSO-bruger på en kursusmaskine – se `instructor/opsaetning.md`, "Login og licenser".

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
  - **Login (single sign-on):** browseren åbner ikke, eller siden hænger. Tryk `c` i terminalen for at kopiere login-adressen og åbn den selv; indsæt koden i terminalen, hvis den beder om det. Hjælper det ikke, så blokerer en proxy eller firewall `claude.ai` eller jeres identity provider (se `instructor/opsaetning.md`, "Hvis installationen fejler").
  - Login lykkes, men Claude Code melder, at kontoen ikke har adgang: deltagerens sæde er ikke tildelt, ikke accepteret, eller sædetypen giver ikke Claude Code. Instruktøren tjekker i organisationens admin-indstillinger (`instructor/opsaetning.md`, "Login og licenser").
  - Deltageren er logget ind med en privat konto i stedet for arbejdskontoen, fordi browseren allerede havde en anden session. Skriv `/logout`, og log ind igen i et privat vindue (kopiér adressen med `c`).
  - **`/status` viser en API-nøgle i stedet for login:** maskinen har rester fra en tidligere opsætning. En API-nøgle vinder over login (dokumentationen, "Authentication precedence": `ANTHROPIC_API_KEY` og `apiKeyHelper` kommer før login fra `/login`). Tjek `Get-ChildItem Env:ANTHROPIC*` og `apiKeyHelper` i `$env:USERPROFILE\.claude\settings.json`, fjern dem, og start en ny terminal.
  - *"You've hit your session limit"* (eller *weekly limit*) allerede i E01: sædets grænse er brugt, ofte fordi deltageren har brugt Claude til andet i dag eller i denne uge. Grænsen er pr. sæde og deles på tværs af modeller – at skifte model hjælper ikke. Sæt deltageren sammen med en sidemand, til grænsen nulstilles, eller bed om flere credits (`instructor/opsaetning.md`, "Kapacitet").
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
- Login med single sign-on er den nye risiko i del A: alle logger ind samtidig mod jeres identity provider, nogle skal bruge MFA, og nogle har aldrig brugt Claude med arbejdskontoen. Sæt en hjælper til de første 15 min, og bed om, at alle har deres MFA-metode ved hånden.
- Brug `/status` som fælles tjek: alle skal kunne læse deres login-metode op. Står der noget andet end organisationens licens, så er det en fejl i opsætningen, ikke hos deltageren.
- Husk ved dagens og kursets slutning at minde om `/logout` og at logge ud af browseren.
- Brug punkt 7 til at vise, at agenten **læser** sig til forståelse: den kender ikke projektet på forhånd.
- Plan mode i punkt 8 er en forsmag på M3. Hold det kort.
- Hvis nogen er færdige tidligt, så lad dem sammenligne svaret fra punkt 7 med `README.md`: hvad fandt agenten, som ikke står i README?
