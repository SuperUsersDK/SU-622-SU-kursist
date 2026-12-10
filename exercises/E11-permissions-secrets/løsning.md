# E11 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs (permissions, permission-modes, sandboxing) 2026-10-26 og afprøvet med Claude Code 2.1.310 på native Windows uden WSL2.

## Fakta til øvelsen
- Regler i `settings.json` under `permissions.allow` / `ask` / `deny`. **Rækkefølge: deny → ask → allow** – første match afgør. En deny på bruger-niveau slår en allow på projekt-niveau. Deny-regler i projektets `.claude/settings.json` gælder med det samme; allow-regler først når mappen er betroet.
- Docs (permissions, "Read and Edit"): *"Read and Edit deny rules apply to Claude's built-in file tools, to file commands Claude Code recognizes in Bash, such as `cat`, `head`, `tail`, `sed`, and `tee`, and to the targets of Bash redirections … They don't apply to a command that reads files without naming them, such as `grep -r pattern .` … or to arbitrary subprocesses that read or write files indirectly, like a Python or Node script that opens files itself."*
- Bash-regler matcher kommandoteksten: `Bash(rm *)` stopper ikke `/bin/rm` eller `bash -c 'rm …'`. Docs: en Bash-regel "isn't a security boundary around the program".
- Sandboxing er OS-håndhævet og dækker kommandoer og deres underprocesser – også et Python-script. Den kører på macOS, Linux og WSL2; *"On native Windows, Claude Code runs commands unsandboxed."* Fil-værktøjer, MCP-servere og hooks kører uden for sandboxen.
- Kommandoer arver Claude Codes miljø, *"including any secrets in its environment"* – en miljøvariabel skjuler ikke en nøgle for agenten.

## Afprøvet (2026-10-26, Claude Code 2.1.310, native Windows uden WSL2)
Med `deny: ["Read(./.env)"]` og kommandoerne eksplicit tilladt:

| Kommando | Resultat |
|---|---|
| `cat .env` (Bash-værktøjet) | `Permission to use Bash with command cat .env has been denied.` |
| `Get-Content .env` (PowerShell-værktøjet) | Afvist: `get-content targeting '…\.env' was blocked.` |
| `python -c "print(open('.env').read())"` (begge shells) | Hele `.env` blev udskrevet |

Ekstraopgaven (sandbox på Windows):

| Settings | Resultat |
|---|---|
| `"sandbox": { "enabled": true }` | Scriptet læste `.env` som før. **Ingen advarsel.** Sandboxen fejler "åben". |
| `+ "failIfUnavailable": true` | Claude Code startede ikke: `sandbox required but unavailable: sandbox is enabled but the Windows sandbox is not active on this session (feature gate off)` |

## Et godt resultat
- Før reglen: agenten læser `.env` uden videre.
- Efter reglen: Read og `cat` afvises. Deltageren ser, at Claude Code er klogere end en naiv tekstregel.
- Deltageren finder selv script-hullet og formulerer konklusionen: regler styrer det, Claude Code kan se; en sandbox styrer det, processen kan gøre – men den findes ikke på native Windows. På vores maskiner er den eneste sikre løsning, at ægte secrets ikke ligger, hvor agenten kan nå dem.
- Ekstraopgaven: deltageren ser, at `sandbox.enabled` på Windows ikke beskytter (om der vises en advarsel, siger dokumentationen ikke – tjek i din version), og at `failIfUnavailable` gør det synligt ved at nægte at starte.
- En allow-regel på `python -m pytest` for både `Bash(...)` og `PowerShell(...)`, der fjerner godkendelsestræthed uden at åbne for mere.
- Punkt 7 (autonomi-stigen): samme opgave i tre modes. Forventet med allow-reglen fra punkt 6: **manual** spørger to gange (redigeringen og `python -m lokalebooking rooms`), **accept edits** én gang (kun kommandoen – den står hverken i allow-listen eller blandt de filkommandoer, accept edits godkender), **auto** typisk ingen (klassifikatoren lader en lokal, læsende kommando køre). Diffen er den samme hver gang – det, der ændrer sig, er, hvem der så den før den skete. Antallet kan afvige: agenten kan vælge en anden vej (fx læse filen med en kommando), og klassifikatoren er skønsmæssig. Docs (permission-modes): Shift+Tab kører `default` → `acceptEdits` → `plan`, og `auto` kommer sidst, når den er tilgængelig (Team/Enterprise-administratorer kan slå den fra med `permissions.disableAutoMode`, og ældre modeller understøtter den ikke). Docs siger ikke, om `/clear` ændrer mode – derfor beder tabellen om at tjekke statuslinjen. Gode svar til a–c: **a)** `acceptEdits` (eller auto) – testene fanger fejl, og du reviewer diffen bagefter; **b)** manual (`default`) eller plan mode, plus deny-regler – og helst ingen secrets i repoet; **c)** `dontAsk` med præcise allow-regler (typisk `-p` og `--allowedTools`), aldrig `bypassPermissions` uden for en isoleret container. Det vigtige er begrundelsen: risiko og fortrydelighed, ikke hvor mange gange man gider trykke ja. Docs (permission-modes): acceptEdits godkender også `mkdir`, `touch`, `rm`, `rmdir`, `mv`, `cp` og `sed` på stier i arbejdsmappen, og med PowerShell-værktøjet `Set-Content`, `Add-Content`, `Clear-Content` og `Remove-Item`. Alle andre kommandoer (fx `python -m pytest` uden allow-regel) spørger stadig. Listen ændrer sig – tjek den i jeres version.

## Tjekket (`tjek/tjek_e11.py`)
Deltagerne kører tjekket til sidst (se README). Det læser kun `.claude/settings.json` (og `settings.local.json` for at kunne sige, at reglen ligger det forkerte sted) – aldrig `.env`.
- **Bestå kræver:** gyldig JSON; en `Read`-regel under `permissions.deny`, der dækker projektets `.env` efter docs' gitignore-regler (`Read(./.env)`, `Read(.env)`, `Read(/.env)`, `Read(**/.env)`, `Read(//**/.env)` ... – ikke `Read(~/.env)`); og allow-regler for `python -m pytest` til både `Bash` og `PowerShell` (punkt 6; `:*` godtages som `*`). Ligger `deny`/`allow` på øverste niveau eller i `settings.local.json`, siger tjekket det.
- **"Husk"-linjer (ikke bestå):** ingen deny- eller ask-regel rammer `python -m pytest` (punkt 5), ingen brede allow-regler som `Bash(python *)`, ingen `sandbox`-blok tilbage fra ekstraopgaven, og et spørgsmål om punkt 4 uden at afsløre hullet.
- Fanger **ikke**: hvad Claude Code faktisk afviste i sessionen (managed settings med `allowManagedPermissionRulesOnly` kan sætte reglerne ud af kraft), om deltageren fandt hullet i punkt 4, og autonomi-stigen og valgene i punkt 7. Det er `/permissions` og gennemgangen.
- `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler på det uændrede projekt, på en deny-regel i `settings.local.json` uden PowerShell-allow og på `Read(~/.env)`, og består på reglerne fra README'en (sammen med E09-hooket) med fire forskellige ankre.

## Typiske fejl
- Deltageren forventer, at `cat` slipper igennem. Brug det: tjek altid adfærden i *din* version frem for at stole på hukommelsen eller et blogindlæg.
- I auto mode kan klassifikatoren selv afvise `python -c …` mod en `.env`. Det er ikke reglen, der virker – det er en skønsmæssig vurdering. Start i manual mode (`--permission-mode default`), så deltageren selv godkender og ser hullet.
- Reglen skrives med forkert anker, fx `Read(~/.env)` (hjemmemappen) eller en absolut sti uden `//` (`Read(/Users/...)` er relativ til settings-kilden, ikke filsystemets rod). `Read(.env)` og `Read(./.env)` betyder det samme (relativt til den mappe, Claude Code kører i). `Read(/.env)` virker også i projektets `.claude/settings.json` – `/` er projektets rod dér – men i `~/.claude/settings.json` peger den på `~/.claude/.env` (code.claude.com/docs/en/permissions, "Where a pattern anchors", tjekket 2026-12-10). Tjek med `/permissions`.
- Deltageren vil lukke hullet med `deny: Bash(python *)`. Det blokerer også `python -m pytest` og hele øvelsesprojektet. Godt diskussionsoplæg: regler kan ikke udtrykke "python må ikke læse .env".
- På Windows med Git Bash slår en `Bash(...)`-deny-regel – også en smal som `Bash(git push *)` – PowerShell-værktøjet fra i hele sessionen, uden advarsel. Undtagelser: settings har også en `PowerShell(...)`-regel, eller `CLAUDE_CODE_USE_POWERSHELL_TOOL=1` er sat (code.claude.com/docs/en/tools-reference, "Bash deny rules also turn off the PowerShell tool"). Har deltageren lagt allow-reglen fra punkt 6 ind, beholder sessionen altså formentlig PowerShell – tjek det i jeres version.
- Kun `Bash(python -m pytest *)` som allow-regel: på Windows kører agenten ofte testene via PowerShell-værktøjet, og så bliver deltageren stadig spurgt. Begge regler skal med (`PowerShell(python -m pytest *)`).
- `allow` lægges uden for `permissions` eller ved siden af `hooks` på øverste niveau. Tjek med `python -m json.tool` og `/permissions`.
- En rigtig `.env` fra et arbejdsprojekt bruges. Kun øvelsesprojektets falske nøgle.

## Instruktørtips
- `.env` ligger bevidst i kursusrepoet og er **ikke** i `.gitignore` (SECRET-1 i `plantede-fejl.md`).
- Afslør ikke script-hullet på forhånd – lad deltagerne selv finde det i punkt 4. README'en har kommandoen gemt i en fold-ud ("Hvis du sidder fast"); peg på den efter ca. 3 min, så alle når resten af øvelsen. Gode egne fund: `python -c …`, et lille script, der åbner filen, eller `grep -r` (docs nævner begge som huller).
- Punkt 7 (tilføjet 2026-11-24, udvidet til en autonomi-stige 2026-12-10 efter feedback om ambitionsniveau) dækker M6-målene "vælge permission mode efter opgave og risiko" og "vurdere, hvor meget autonomi en opgave tåler". Stigen tager ca. 5 min (tre korte kørsler); er I bagud, så kør den som demo på storskærm og tag diskussionsdelen (a–c) i plenum.
- Hele øvelsen kører på native Windows uden WSL2. Sandboxen findes ikke der – det er netop pointen i ekstraopgaven. Selve sandboxen forklares på M6-slides ("Sandbox: grænsen i styresystemet" og "Og på Windows?").
- Ekstraopgaven: tjek, at deltagerne fjerner `sandbox`-blokken igen. Med `failIfUnavailable` kan de ellers ikke starte Claude Code i projektet.
- Ekstraopgavens spørgsmål om miljøvariabler: en miljøvariabel arver kommandoer, agenten kører. Det er den samme grund til, at en nøgle ikke bør ligge i `ANTHROPIC_API_KEY`. Kursusmaskinerne har ingen delt nøgle (deltagerne logger ind med egen licens), så brug i stedet spørgsmålet: *hvad ligger der på maskinen, som en agent kunne nå, hvis den fik lov at køre et script?* Deltagerens eget login er et eksempel: dokumentationen siger, at Claude Code på Windows gemmer det i `%USERPROFILE%\.claude\.credentials.json` (code.claude.com/docs/en/authentication, 2026-12-07) – altså et sted, hvor et script kan nå det. Derfor `/logout` efter kurset. Bed ikke deltagerne åbne eller lede efter filen.
- Deltagerne kan have egne `permissions`-regler i brugerens og projektets `settings.json`, kun hvis organisationens managed settings tillader det (`allowManagedPermissionRulesOnly` må ikke være slået til). Er den det, virker punkt 2–3 ikke – se `instructor/opsaetning.md`, "Krav til organisationens indstillinger".
- Kobl til T3/E07: hvis vejr-serverens instruktion havde fået agenten til at køre et script, ville deny-reglen ikke have stoppet det.
