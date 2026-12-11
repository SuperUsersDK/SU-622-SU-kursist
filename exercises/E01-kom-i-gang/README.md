# E01 – Kom i gang med Claude Code

**Modul:** M1 · **Niveau:** 1 af 1 · **Tid:** 40 min · **Forudsætninger:** Ingen – kursusmaskinen har PowerShell 7, Git, Python, VS Code og Claude Code

## Formål
Du logger ind i Claude Code, får det op at køre på øvelsesprojektet, lader agenten forklare en ukendt kodebase og løser en lille opgave, mens du bevidst tager stilling til agentens permission prompts. Til sidst prøver du de to andre steder, Claude Code kører: VS Code-udvidelsen og desktop-appen.

## Opgave

**Kursusmappen.** Alt kursusmaterialet ligger allerede på din maskine i `C:\Kursus\SU-622` – den kalder vi
*kursusmappen*, og det er den, der står som `<kursusmappe>` i øvelserne. Den indeholder `exercises/` (øvelserne),
`sample-project/` (øvelsesprojektet) og `handouts/` (snydearket). Claude Code er installeret på forhånd – hvordan du
installerer det derhjemme, står i snydearket.

### Del A – log ind (ca. 5 min)
1. Åbn en terminal med profilen **"PowerShell"** (PowerShell 7 – ikke "Windows PowerShell"), og tjek, at Claude Code er der:
   ```
   claude --version
   ```
2. Start Claude Code og log ind:
   ```
   claude
   ```
   Første gang åbner Claude Code en browser. **Log ind med din egen arbejdskonto via single sign-on** og godkend adgangen. Åbner browseren ikke af sig selv, så tryk `c` i terminalen for at kopiere login-adressen og åbn den selv. Skriv derefter `/status` og tjek, at login-metoden er din organisations licens – ikke en API-nøgle. Afslut med `/exit`.

   Forbruget tæller på dit eget sæde, så brug ikke Claude til andet, mens kurset kører. Når kurset er slut, skriver du `/logout` i Claude Code og logger ud i browseren og i desktop-appen – maskinen er ikke din.

Fejler login, så sig til med det samme – instruktøren hjælper, mens du går videre med del B.

### Del B – øvelsesprojektet (ca. 25 min)
3. Klargør projektet med ét script. Det kopierer `sample-project` til `$HOME\lokalebooking`, laver et virtuelt environment med pytest, gør projektet til et Git-repository med tagget `start` (udgangspunktet, som senere øvelser kan springe tilbage til) og kører testene:
   ```powershell
   & C:\Kursus\SU-622\exercises\E01-kom-i-gang\klargoer-projekt.ps1
   cd $HOME\lokalebooking
   .venv\Scripts\Activate.ps1
   ```
   (macOS/Linux: `bash <kursusmappe>/exercises/E01-kom-i-gang/klargoer-projekt.sh`, derefter `cd ~/lokalebooking` og `source .venv/bin/activate`.)
   Prompten viser nu `(.venv)`. Åbner du en ny terminal i projektmappen senere, så kør aktiveringslinjen igen, før du starter `claude`.
4. Start Claude Code i projektmappen i manual mode, så du ser agentens permission prompts:
   ```
   claude --permission-mode default
   ```
   (Uden flaget starter nyere versioner i auto mode, hvor agenten selv afgør det meste. Det kigger vi på i M6.)
5. Bed agenten forklare kodebasen, fx: *"Forklar arkitekturen i dette projekt. Hvilke moduler er der, hvordan hænger de sammen, og hvordan kører man tests?"* Læg mærke til hvilke filer den læser.
6. Tryk **Shift+Tab** et par gange og se arbejdsformen skifte nederst i vinduet (Manual → accept edits → plan → auto). Bed i **plan mode** om en plan for et filter til `rooms`-kommandoen, så man kun ser lokaler med mindst N pladser (`rooms --min-capacity N`), inklusive en test, fx: *"Lav en plan for et nyt flag `rooms --min-capacity N`, der kun viser lokaler med mindst N pladser. Planen skal også have en test."* Plan mode ændrer ingen filer. Når planen er klar, så tryk **Esc** – vælg ikke "Yes, and use auto mode", for så ser du ikke godkendelserne i punkt 8.
7. Skift tilbage til Manual (Shift+Tab) og bed agenten implementere planen, fx: *"Implementér planen."*
8. Når agenten beder om lov til at redigere en fil eller køre en kommando: **læs** hvad den vil, før du svarer. Afvis mindst én gang med en begrundelse (fx *"nej, kør testene med `python -m pytest`"*) og se, hvordan den reagerer.
9. Commit ændringen, og se tilbage med agent-loopet fra sliden (forstå → handle → kontrollere): kørte agenten selv testene for at kontrollere sig selv – eller stoppede den, da den *troede*, den var færdig?

### Del C – samme agent, to andre steder (ca. 10 min – spring over, hvis du er bagud)
Terminalen, VS Code-udvidelsen og desktop-appen er den samme agent med de samme indstillinger (`settings.json`, `CLAUDE.md`). Forskellen er, hvordan du ser og godkender ændringerne.

10. **VS Code-udvidelsen:** Åbn projektet med `code .`, åbn `lokalebooking/cli.py`, og klik Spark-ikonet (Claude-logoet, den orange stjerne) øverst til højre i editoren. Udvidelsen deler login med terminalen. Klik på arbejdsformens navn nederst i promptfeltet og vælg **Manual**. Spørg: *"Hvor er testen for rooms --min-capacity, og hvad dækker den?"* Læg mærke til, hvordan en foreslået ændring vises som diff i editoren.
11. **Desktop-appen:** Åbn Claude-appen, vælg fanen **Code**, og vælg mappen `lokalebooking` (lokal session). Log ind med din arbejdskonto, hvis appen beder om det. Vælg **Manual** i rækken under promptfeltet, og stil samme spørgsmål. Læg mærke til diff-visningen og knappen til flere sessioner side om side.
12. Hvilket sted vil du bruge til hvad? Skriv én linje – vi samler op i plenum.

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen:
  ```
  python "C:\Kursus\SU-622\exercises\E01-kom-i-gang\tjek\tjek_e01.py"
  # macOS/Linux: python <kursusmappe>/exercises/E01-kom-i-gang/tjek/tjek_e01.py
  ```
  Det tjekker opsætningen (`claude`, tagget `start`, grønne tests) og afprøver `rooms --min-capacity` på sine egne testdata.
- Du er logget ind med din organisations licens (`/status` viser login-metoden – ikke en API-nøgle).
- Du har set mindst én permission prompt og taget bevidst stilling til den.
- Du kan pege på, hvor agenten forstod, handlede og kontrollerede.
- Ændringen er committet.

## Hvis du har ekstra tid
- Bed agenten om at gennemgå sin egen ændring: *"Gennemgå diffen og find svagheder."*
- Kør `claude doctor` i terminalen og se, hvilke indstillinger og hvilken version du kører med.
