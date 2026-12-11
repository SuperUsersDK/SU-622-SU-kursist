# E01 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26; login med single sign-on mod /authentication og /costs 2026-12-07.
Ændret 2026-12-10 efter første hold ("for meget opsætning i starten"): Claude Code og desktop-appen er installeret af
instruktøren (`setup.ps1`), del A er kun login, del B klargør projektet med `klargoer-projekt.ps1`, og del C viser
VS Code-udvidelsen og desktop-appen. Del C er verificeret mod /vs-code, /vs-code-guide, /desktop og /desktop-quickstart
2026-12-10, men ikke afprøvet med en SSO-bruger på en kursusmaskine – se `instructor/opsaetning.md`.
`klargoer-projekt.ps1` er afprøvet i PowerShell 7 på Windows 2026-12-10 (60 grønne tests, tag `start`, rent
arbejdstræ); `klargoer-projekt.sh` er ikke afprøvet på macOS/Linux.

## Et godt resultat
- Forklaringen i punkt 5 nævner lagene (`cli.py` → `BookingService` i `booking.py` → `Storage`), de øvrige moduler (rapporter, kalendereksport, forplejning, medarbejderregister) og `legacy/`-importen, og at testene køres med `python -m pytest`. Bedre endnu, hvis agenten har fundet `docs/architecture.md`.
- `cli.py` har fået `--min-capacity` på `rooms`-subparseren (`type=int`), og filtreringen ligger enten i CLI'en eller som en parameter til `BookingService.list_rooms(min_capacity=...)`. Det sidste er at foretrække, fordi det kan testes uden at gå gennem argparse, og det følger mønstret fra det eksisterende `--building`-filter. Lagde agenten mærke til det mønster?
- En test i `tests/test_booking.py`, fx at `list_rooms(min_capacity=5)` kun returnerer `Large` i test-fixturen.
- Punkt 9 (agent-loopet): forstå = den læste `cli.py`, `booking.py` og testene; handle = den redigerede og skrev testen;
  kontrollere = den kørte `python -m pytest` og læste outputtet. Kørte den ikke testene selv, er det præcis pointen:
  uden kontrol stopper loopet, når agenten *tror*, den er færdig (fører til M5's feedback-loops).
- Forventet output af `python -m lokalebooking rooms --min-capacity 8`:
  ```
  amalienborg    Amalienborg      8 seats  whiteboard
  kronborg       Kronborg        12 seats  screen, video
  rosenborg      Rosenborg       20 seats  screen, video, whiteboard
  ```
  Bemærk: "mindst 8" betyder `>=`. Hvis Amalienborg mangler, har agenten brugt `>` – en god anledning til at tale om præcise krav (M3).
- Del C: deltageren kan sige, hvad der er ens (samme agent, login, `settings.json`, `CLAUDE.md`) og forskelligt (diff i editoren, rækken med arbejdsformer, parallelle sessioner i appen, nogle kommandoer kun i CLI'en).

## Tjekket (`tjek/tjek_e01.py`)
Tjekker opsætningen (`claude` på PATH, tagget `start`, grøn testsuite) og afprøver `rooms --min-capacity 8` på egne data
(lokaler med 4, 8 og 12 pladser): 8 og 12 skal vises, 4 ikke, og uden filter vises alle. Det fanger `>` i stedet for `>=`.
Fanger **ikke**: om deltageren er logget ind med licensen (det er `/status`), og om permission prompts blev læst.

## Typiske fejl
- Agenten ændrer `data/*.json` som en del af "afprøvningen" (fx ved at oprette en booking). Vis `git status` – det er en god indgang til M2 (instruktioner) og T1 (fortryd).
- Deltagere accepterer alle permission prompts uden at læse dem. Stop op og spørg: "Hvad var det, du lige gav lov til?"
- Agenten forsøger at køre `pytest` direkte i stedet for `python -m pytest`, og det fejler, fordi `pytest` ikke er på PATH (især på Windows).
- **Login (del A):**
  - Terminalen er åbnet som "Windows PowerShell" (5.1) i stedet for "PowerShell" (7).
  - `claude` findes ikke: maskinen er ikke klargjort (se `instructor/opsaetning.md`, dagen-før-tjekket), eller
    terminalen blev åbnet, før installationen satte PATH (åbn en ny). `Get-Command claude` viser, hvor den ligger –
    winget lægger den i `$env:ProgramFiles\WinGet\Links`. `setup.ps1 -KunTjek` tjekker hele maskinen uden at ændre noget.
  - **Single sign-on:** browseren åbner ikke, eller siden hænger. Tryk `c` i terminalen for at kopiere login-adressen og åbn den selv; indsæt koden i terminalen, hvis den beder om det. Hjælper det ikke, så blokerer en proxy eller firewall `claude.ai` eller jeres identity provider (se `instructor/opsaetning.md`).
  - Login lykkes, men Claude Code melder, at kontoen ikke har adgang: deltagerens sæde er ikke tildelt, ikke accepteret, eller sædetypen giver ikke Claude Code. Instruktøren tjekker i organisationens admin-indstillinger (`instructor/opsaetning.md`, "Login og licenser").
  - Deltageren er logget ind med en privat konto i stedet for arbejdskontoen, fordi browseren allerede havde en anden session. Skriv `/logout`, og log ind igen i et privat vindue (kopiér adressen med `c`).
  - **`/status` viser en API-nøgle i stedet for login:** maskinen har rester fra en tidligere opsætning. En API-nøgle vinder over login (dokumentationen, "Authentication precedence"). Tjek `Get-ChildItem Env:ANTHROPIC*` og `apiKeyHelper` i `$env:USERPROFILE\.claude\settings.json`, fjern dem, og start en ny terminal.
  - *"You've hit your session limit"* (eller *weekly limit*) allerede i E01: sædets grænse er brugt. Sæt deltageren sammen med en sidemand, til grænsen nulstilles, eller bed om flere credits (`instructor/opsaetning.md`, "Kapacitet").
- **Klargøring (del B):**
  - Git-fejl i trin 3: scriptet fjerner kopien igen. Mangler Git blot navn og e-mail, sætter scriptet selv en identitet for projektet (`Kursist`) – deltageren skal aldrig konfigurere Git. Fejler det alligevel, så kør scriptet igen og se Git's fejlbesked.
  - "Mappen findes allerede": deltageren har kørt scriptet før. Omdøb mappen, eller fortsæt i den, hvis `git tag` viser `start`.
  - `No module named pytest` senere: environmentet er ikke aktiveret i den terminal. Kør `.venv\Scripts\Activate.ps1` i projektmappen (prompten viser `(.venv)`).
  - Scripts må ikke køres (`running scripts is disabled`): deltageren står i Windows PowerShell 5.1, hvor standarden er
    Restricted. PowerShell 7's standard på Windows er RemoteSigned, så lokale scripts (og `Activate.ps1`) kører. Skift
    til "PowerShell"-profilen; hjælper det ikke, så `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- Deltageren starter med `claude` uden `--permission-mode default` og ser ingen permission prompts, fordi standarden i nyere versioner er auto mode. Skift til Manual med Shift+Tab.
- **Del C:** VS Code-udvidelsen starter også i auto mode – vælg Manual ved at klikke på arbejdsformens navn nederst i promptfeltet. Udvidelsen lægger ikke `claude` på PATH (den har sin egen kopi); terminalen i VS Code bruger den installerede CLI. Desktop-appen kan bede om et separat login.

## Instruktørtips
- Del A tager ca. 5 min nu. Login med single sign-on er den største risiko: alle logger ind samtidig mod jeres identity provider, og nogle skal bruge MFA. Bed om, at alle har deres MFA-metode ved hånden.
- Brug `/status` som fælles tjek: alle skal kunne læse deres login-metode op.
- Husk ved dagens og kursets slutning at minde om `/logout` og at logge ud af browseren og desktop-appen.
- Brug punkt 5 til at vise, at agenten **læser** sig til forståelse: den kender ikke projektet på forhånd.
- Plan mode i punkt 6 er en forsmag på M3. Hold det kort.
- Del C er valgfri for den, der er bagud – men saml op på punkt 12 i plenum (1–2 min): hvem foretrækker hvad, og hvorfor? Det er M1-målet "Vælge mellem terminal og VS Code" (og appen).
