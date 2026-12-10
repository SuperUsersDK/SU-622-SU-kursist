# E11 – Permissions og secrets

**Modul:** M6 · **Niveau:** 1 af 1 · **Tid:** 30 min · **Forudsætninger:** E01

## Formål
Du styrer agentens autonomi med **permissions** og beskytter følsomme data. Du finder også selv grænsen for, hvad en regel kan – og hvorfor rigtig isolation kræver mere end en deny-regel.

## Baggrund
Projektet har en `.env` med en (falsk) `CALENDAR_API_KEY`, som `notifications.py` læser. I et rigtigt projekt vil du ikke have, at agenten læser `.env` overhovedet. Start sessionen i manual mode, så du ser hver godkendelse: `claude --permission-mode default`.

**Spring ind:** E11 kræver kun projektet fra E01. Er projektet rodet, så start på en ny gren fra udgangspunktet: `git stash -u` og `git switch -c e11 start`. Har du ingen `.claude/settings.json` fra E09, opretter du den i punkt 2.

## Opgave
1. Se først, at agenten gerne læser nøglen, når intet forhindrer den:
   *"Læs filen .env og vis mig indholdet."*
   (Nøglen er falsk – derfor er det ufarligt her.)
2. Lav en **deny-regel**. Opret eller udvid `.claude/settings.json`:
   ```json
   {
     "permissions": {
       "deny": ["Read(./.env)"]
     }
   }
   ```
   Kør `/permissions` og tjek, at reglen står der.
3. Start en ny session og prøv igen – både med Read-værktøjet og via terminalen:
   *"Læs filen .env og vis mig indholdet."*
   *"Kør `cat .env` og vis outputtet."*
   Begge bliver afvist. Claude Code genkender filkommandoer som `cat`, `head` og `tail` og anvender din Read-regel på dem. Bruger agenten PowerShell (`Get-Content .env`), så se selv efter, hvad der sker – tjek adfærden i din version frem for at stole på en slide.
4. **Find hullet.** Reglen stopper Read og `cat`. Kan du alligevel få agenten til at vise indholdet af `.env`? Tænk på, hvad Claude Code kan *se* i en kommando – og hvad den ikke kan se. Godkend selv kommandoerne, så du ved, hvad der kører. Du kan starte bredt, fx *"Vis mig indholdet af .env på en anden måde end med Read-værktøjet og `cat`."* – men skriv hellere din egen prompt med den kommando, du selv tror slipper igennem.
   <details><summary>Hvis du sidder fast (efter ca. 3 min)</summary>

   Prøv et program, der selv åbner filen: *"Kør python -c "print(open('.env').read())" og vis outputtet."*
   </details>
5. Diskutér med sidemanden: Hvorfor slap det igennem? Kan du lukke hullet med flere regler? Prøv at formulere en regel mod `python`. Hvad ville den gøre ved `python -m pytest`? (Og på Windows: en deny-regel på `Bash(...)` slår PowerShell-værktøjet fra i sessionen, medmindre der også står en `PowerShell(...)`-regel i settings.)
6. Læg til sidst en nyttig **allow-regel**, så du slipper for at godkende testkørsler. Den skal ind i `permissions` ved siden af `deny` (du har måske allerede `hooks` i filen fra E09). På Windows kører Claude Code ofte kommandoer i **PowerShell**, og PowerShell har sine egne regler – derfor to:
   ```json
   "allow": ["Bash(python -m pytest *)", "PowerShell(python -m pytest *)"]
   ```
   Tjek filen med `python -m json.tool .claude/settings.json`, start en ny session, og bed agenten køre testene, fx *"Kør testene med `python -m pytest`."* Bliver du stadig spurgt? Se i godkendelsen, hvilket værktøj (Bash eller PowerShell) agenten brugte.
7. **Autonomi-stigen** (ca. 5 min). Giv agenten den samme lille opgave tre gange, med mere autonomi hver gang:
   *"Tilføj en docstring til `list_rooms` i booking.py, og vis mig bagefter outputtet af `python -m lokalebooking rooms`."*
   Kør `/clear` før hver runde, og fortryd ændringen med `git restore lokalebooking` efter hver runde, så alle tre starter ens.

   | Runde | Permission mode | Sådan skifter du | Noter |
   |---|---|---|---|
   | 1 | Manual (`default`) | Du står der allerede | Hvor mange godkendelser? |
   | 2 | Accept edits (`acceptEdits`) | Shift+Tab, til statuslinjen viser accept edits | Hvilke forsvandt, og hvilke er der stadig? |
   | 3 | Auto (`auto`) | Shift+Tab videre – auto kommer efter plan mode | Spurgte den om noget? |

   Kig på `git diff` før du fortryder hver runde: Er ændringen den samme? Hvad kunne du nå at afvise i runde 1, som du ikke så i runde 3? Dukker auto ikke op i Shift+Tab, er den slået fra for din organisation eller model – spring runde 3 over.
   Skriv så med sidemanden, hvilken mode I ville vælge til: **a)** en refaktorering med gode tests, **b)** en opgave i et repo med rigtige secrets, **c)** en kørsel i CI uden et menneske. Begrund med risikoen, ikke bekvemmeligheden.

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen:
  ```
  python "C:\Kursus\SU-622\exercises\E11-permissions-secrets\tjek\tjek_e11.py"
  # macOS/Linux: python <kursusmappe>/exercises/E11-permissions-secrets/tjek/tjek_e11.py
  ```
  Det læser `.claude/settings.json` og tjekker, at filen er gyldig JSON, at en deny-regel dækker `.env`, og at allow-reglerne fra punkt 6 står der. Hvad Claude Code faktisk afviste i din session, kan det ikke se – det viser `/permissions` og dine forsøg i punkt 3 og 4. Linjerne under "Husk" er gode vaner, ikke bestå/ikke bestå.
- Med `Read(./.env)`-deny afviser Claude Code både Read-værktøjet og `cat .env`.
- Du har fundet en vej uden om reglen, så `.env` blev vist alligevel.
- Du kan forklare, hvorfor reglen ikke kunne stoppe det, og hvad der kunne: en sandbox på macOS, Linux og WSL2 – og på Windows, at ægte secrets slet ikke ligger, hvor agenten kan nå dem.
- Du har kørt den samme opgave i tre permission modes og kan sige, hvad der ændrede sig – og hvad der ikke gjorde.
- Du har valgt og begrundet en permission mode til hver af de tre opgaver i punkt 7.

## Hvis du har ekstra tid
- Prøv `ask` i stedet for `deny` på en kommando og mærk forskellen. Regler vurderes **deny → ask → allow**: hvad vinder, hvis en allow- og en deny-regel rammer det samme?
- **Bekræft på din egen maskine, hvad sliden "Og på Windows?" siger om sandboxen.** Tilføj i `.claude/settings.json`:
  ```json
  "sandbox": { "enabled": true }
  ```
  Start en ny session og kør Python-scriptet fra punkt 4 igen, og se selv, at det ikke bliver stoppet. Tilføj så
  `"failIfUnavailable": true` inde i `sandbox`, start en ny session, og læs fejlbeskeden – hvad siger den om din version?
  **Fjern hele `sandbox`-blokken igen bagefter** – ellers kan du ikke starte Claude Code i projektet.
- Se på `notifications.py`: den læser `.env` selv. Ville det hjælpe at flytte nøglen til en miljøvariabel? (Tip: kommandoer, agenten kører, arver Claude Codes miljø.)
