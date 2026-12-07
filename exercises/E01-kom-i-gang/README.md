# E01 – Kom i gang med Claude Code

**Modul:** M1 · **Niveau:** 1 af 1 · **Tid:** 40 min (heraf ca. 10 min installation) · **Forudsætninger:** Ingen – kursusmaskinen har PowerShell 7, Git og Python

## Formål
Du installerer Claude Code, får det op at køre på øvelsesprojektet, lader agenten forklare en ukendt kodebase og løser en lille opgave, mens du bevidst tager stilling til agentens permission prompts.

## Opgave

**Kursusmappen.** Alt kursusmaterialet ligger allerede på din maskine i mappen `C:\Kursus\SU-622` – den kalder vi
*kursusmappen*, og det er den, der står som `<kursusmappe>` i øvelserne. Du skal ikke hente eller klone noget først. Den indeholder `exercises/`
(øvelserne), `sample-project/` (øvelsesprojektet) og `handouts/` (snydearket). Tjek, at den findes:
```powershell
ls C:\Kursus\SU-622
```
Mangler mappen, så sig til – instruktøren hjælper.

### Del A – installér Claude Code og log ind (ca. 10 min)
1. Åbn en terminal med profilen **"PowerShell"** – ikke "Windows PowerShell". Tjek, at det er PowerShell 7:
   ```powershell
   $PSVersionTable.PSVersion
   ```
   Den skal vise 7.x.
2. Installér Claude Code med den native installer, som selv holder sig opdateret:
   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```
   (macOS/Linux: `curl -fsSL https://claude.ai/install.sh | bash`)
3. Luk terminalen, åbn en ny, og tjek installationen:
   ```
   claude --version
   claude doctor
   ```
   Siger terminalen, at `claude` ikke findes, så har installeren lagt `claude.exe` i `%USERPROFILE%\.local\bin`, men ikke
   sat mappen på PATH (installeren skriver det under *Setup notes*). Sæt den selv – kun første gang:
   ```powershell
   $bin = "$env:USERPROFILE\.local\bin"
   $sti = [Environment]::GetEnvironmentVariable('PATH', 'User')
   if (($sti -split ';') -notcontains $bin) { [Environment]::SetEnvironmentVariable('PATH', "$sti;$bin", 'User') }
   ```
   Luk terminalen, åbn en ny, og kør `claude --version` igen.
4. Start Claude Code:
   ```
   claude
   ```
   (Her er arbejdsformen ligegyldig – du starter kun for at logge ind. Fra punkt 6 starter vi i manual mode.)
   Første gang åbner Claude Code en browser. **Log ind med din egen arbejdskonto via single sign-on** – på samme måde som, når du logger ind på jeres andre firmasystemer – og godkend adgangen. Åbner browseren ikke af sig selv, så tryk `c` i terminalen for at kopiere login-adressen, åbn den i browseren, og indsæt koden i terminalen, hvis den beder om det. Når terminalen siger, at du er logget ind, så skriv `/status` og tjek, at login-metoden er din organisations licens – ikke en API-nøgle. Afslut med `/exit`.
   Du bruger din egen licens, så forbruget tæller på dit eget sæde. Brug derfor ikke Claude til andet arbejde, mens kurset kører. Når kurset er slut, skriver du `/logout` i Claude Code og logger også ud af din konto i browseren – maskinen er ikke din.

Fejler noget i del A, så sig til med det samme – instruktøren hjælper, mens resten går videre.

### Del B – øvelsesprojektet
5. Kopiér `sample-project` til din egen arbejdsmappe og gør den til et Git-repository.

   PowerShell 7 (Windows):
   ```powershell
   Copy-Item -Recurse C:\Kursus\SU-622\sample-project $HOME\lokalebooking
   cd $HOME\lokalebooking
   ```
   bash:
   ```bash
   cp -r <kursusmappe>/sample-project ~/lokalebooking
   cd ~/lokalebooking
   ```
   Lav et **virtuelt environment** til projektet og installér pytest i det. Python er ikke sat op med pytest globalt, og
   den slags pakker hører hjemme i projektets eget environment (`.venv/` er ignoreret af Git).

   PowerShell 7 (Windows):
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements-dev.txt
   ```
   bash:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-dev.txt
   ```
   Prompten viser nu `(.venv)`. Environmentet gælder kun i den terminal, hvor du aktiverede det: **åbner du en ny
   terminal i projektmappen** (fx i en senere øvelse), så kør aktiveringslinjen igen, før du starter `claude` – så
   bruger agentens `python -m pytest` også environmentet.

   Har du ikke brugt Git på maskinen før, så sæt dit navn og din e-mail først (ellers fejler `git commit`):
   ```
   git config --global user.name "Dit Navn"
   git config --global user.email "dig@firma.dk"
   ```
   Derefter (begge):
   ```
   git init
   git add .
   git commit -m "Udgangspunkt"
   git tag start
   python -m pytest
   ```
   Tagget `start` markerer projektets udgangspunkt. Det skal bruges i E10 på dag 2.
6. Start Claude Code i projektmappen i manual mode, så du ser agentens permission prompts:
   ```
   claude --permission-mode default
   ```
   (Nyere versioner starter ellers i auto mode, hvor agenten selv afgør det meste. Det kigger vi på i M6.)
7. Bed agenten forklare kodebasen (er du bagud, så nøjes med et kort spørgsmål og gå videre til punkt 8), fx: *"Forklar arkitekturen i dette projekt. Hvilke moduler er der, hvordan hænger de sammen, og hvordan kører man tests?"* Læg mærke til hvilke filer den læser.
8. Tryk **Shift+Tab** et par gange og se, hvordan arbejdsformen skifter nederst i vinduet (Manual → accept edits → plan → auto). Stil i **plan mode** spørgsmålet: *"Hvordan ville du tilføje et filter til `rooms`-kommandoen, så man kun ser lokaler med mindst N pladser?"* Agenten må ikke ændre filer i plan mode – kun undersøge og foreslå. Når planen er klar, spørger Claude Code, om den skal udføres: tryk **Esc**, eller vælg **"Tell Claude what to change"** (hedder i nogle versioner "No, keep planning") – så bliver du i plan mode. Vælg hverken "Yes, and use auto mode" (slår auto mode til, så du ikke ser de godkendelser, punkt 10 handler om) eller "Yes, manually approve edits" (så begynder agenten at rette filer, før du har skiftet tilbage i punkt 9).
9. Skift tilbage til Manual (Shift+Tab) og bed agenten implementere filteret som `rooms --min-capacity N`, inklusive en test.
10. Når agenten beder om lov til at redigere en fil eller køre en kommando: **læs** hvad den vil, før du svarer. Vælg ikke "Yes, and switch to auto mode", hvis den dukker op – så er du ude af manual. Afvis mindst én gang med en begrundelse (fx *"nej, kør testene med `python -m pytest`"*) og se hvordan den reagerer.
11. Kør selv `python -m pytest` og `python -m lokalebooking rooms --min-capacity 8`, og commit ændringen.
12. Se tilbage på punkt 9–10 med agent-loopet fra sliden (forstå → handle → kontrollere): hvad gjorde agenten i hvert trin? Kørte den selv testene for at kontrollere sig selv – eller stoppede den, da den *troede*, den var færdig?

## Når du er færdig
- `claude --version` og `claude doctor` virker, og du er logget ind med din organisations licens (`/status` viser login-metoden – ikke en API-nøgle).
- `python -m lokalebooking rooms --min-capacity 8` viser kun Kronborg, Rosenborg og Amalienborg.
- `python -m pytest` er grøn, og der er en ny test for filteret.
- Du har set mindst én permission prompt og taget bevidst stilling til den.
- Du kan pege på, hvor agenten forstod, handlede og kontrollerede i punkt 9–10.
- Ændringen er committet, og `git tag` viser `start`.

## Hvis du har ekstra tid
- Prøv udvidelsen Claude Code for VS Code på samme projekt og sammenlign med terminalen.
- Bed agenten om at gennemgå sin egen ændring: *"Gennemgå diffen og find svagheder."*
