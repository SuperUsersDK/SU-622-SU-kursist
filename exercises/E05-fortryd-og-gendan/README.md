# E05 – Fortryd og gendan (tilvalg)

**Modul:** T1 (Tilvalg) · **Niveau:** 1 af 1 · **Tid:** 15 min · **Forudsætninger:** E01

## Formål
Du prøver, hvordan du kommer tilbage, når agenten har lavet mere end du kan overskue – med checkpoints/rewind i Claude Code og med Git – og hvad hver af dem kan og ikke kan.

## Opgave
1. Sørg for at `git status` er ren. Commit ellers først.
2. Start en ny session i manual mode (`claude --permission-mode default`). Giv agenten en bred opgave, og lad den arbejde et par minutter (godkend gerne dens ændringer – eller skift med Shift+Tab til accept edits, så du ikke skal godkende hver redigering; kommandoer som at køre programmet spørger stadig):
   *"Omskriv lagringen fra JSON-filer til SQLite. Start med at køre et lille Python-script, der kopierer de nuværende bookinger over i `data/bookings.db`, så der er data at teste med. Kør programmet til sidst for at vise, at det virker."*

   Er agenten ikke færdig efter ca. 4 minutter, så tryk **Esc** og gå videre – halvfærdigt arbejde er netop det, du skal kunne fortryde.
3. Se hvor meget der er ændret:
   ```
   git status
   git diff --stat
   ```
   Læg mærke til nye filer – fx `data/bookings.db`, som blev oprettet, da agenten kørte sit script.
4. Brug **rewind**: tryk **Esc** to gange på en tom prompt (eller skriv `/rewind`), vælg din prompt fra punkt 2, og vælg at gendanne koden (eller kode og samtale).
5. Kør `git status` igen. Hvad er gendannet, og hvad er der stadig? (Hint: ændringer lavet af kommandoer, agenten kørte i terminalen, er ikke med i checkpoints.)
6. Ryd resten op med Git. Kig altid først:

   ```
   git restore .
   git clean -n
   ```
   Hvis listen fra `git clean -n` kun indeholder filer, du vil af med:
   ```
   git clean -f
   ```
7. Diskutér med sidemanden: Hvornår bruger du rewind, og hvornår bruger du Git?

## Når du er færdig
- `git status` er ren, og `python -m pytest` er grøn.
- Du kan forklare forskellen på et checkpoint og en commit, og nævne mindst én ting rewind ikke gendanner.

## Hvis du har ekstra tid
- Prøv at bruge rewind til kun at gendanne **samtalen** og ikke koden. Hvornår kunne det være nyttigt?
- Lav opgaven i punkt 2 igen, men bed agenten arbejde på en ny Git-branch, fx *"Opret en ny Git-branch, `sqlite-forsoeg`, og arbejd kun på den: omskriv lagringen fra JSON-filer til SQLite som før."* Hvordan ændrer det oprydningen?
