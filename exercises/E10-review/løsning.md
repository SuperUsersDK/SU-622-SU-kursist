# E10 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26 (Claude Code 2.1.310), `/code-review` igen 2026-11-30 (code-review-local): uden mål gennemgår `/code-review` den aktuelle branch og ucommittede ændringer; med et mål (PR-nummer, branch, sti eller revisionsinterval som `HEAD~1..HEAD`) kun det. Alias `/review`; `--fix` retter fundene.

## De plantede fejl i patchen
Patchen `pr-ugentlige-bookinger.patch` tilføjer `BookingService.create_weekly_bookings`, en `book-weekly`-CLI-kommando og testen `tests/test_weekly.py`. Tre bevidste problemer (se også `instructor/plantede-fejl.md`, PR-1–PR-3):

| ID | Slags | Problem |
|---|---|---|
| **PR-1** | Korrekthed (off-by-one) | `for i in range(1, weeks)` springer den første uge (selve `start`-datoen) over og laver kun `weeks-1` bookinger. Beder man om 4 uger fra 9. dec., får man 3 – og 9. december bliver aldrig booket. |
| **PR-2** | Slugt fejl | `except BookingError: continue` sluger konflikter lydløst. Er en uge allerede optaget, springes den bare over, og brugeren får færre bookinger uden besked. |
| **PR-3** | Værdiløs test | `test_weekly_booking_creates_bookings` booker i et tomt lokale og tjekker kun `assert created` (listen er ikke-tom). Den fanger hverken off-by-one'en (3 ≠ 4), de forkerte datoer eller den slugte konflikt. Den er grøn og beviser ingenting. |

### Sådan ses de
```
# PR-1: bad om 4, fik 3, og 2026-12-09 mangler
python -m lokalebooking book-weekly --room rosenborg --title S --organizer A --start "2026-12-09 09:00" --end "2026-12-09 09:30" --attendees 3 --weeks 4
# -> Booked #9 2026-12-16, #10 2026-12-23, #11 2026-12-30

# PR-2: Kronborg er optaget 2026-12-09 09:00-11:00 (booking #4)
python -m lokalebooking book-weekly --room kronborg --title S --organizer A --start "2026-12-02 09:00" --end "2026-12-02 10:00" --attendees 3 --weeks 3
# -> kun Booked #9 2026-12-16. 2. dec. mangler (PR-1), 9. dec. er slugt lydløst (PR-2)

git restore data/bookings.json   # ryd op efter forsøgene
```
Afprøvet 2026-10-26 mod en frisk kopi med patchen lagt ind.

Bemærk: et ukendt lokale (fx `--room small`, som kun findes i test-fixturen) giver **ingen** bookinger og **ingen** fejl – også det er PR-2. Brug det som bonusfund, hvis en deltager skriver forkert lokale.

### Andre gyldige fund (ikke plantet, men rigtige)
- **`book-weekly` bruger ikke projektets `local_datetime`.** Patchen parser `--start`/`--end` med `datetime.fromisoformat`, mens resten af CLI'en bruger `local_datetime` (som afviser tidszoner og giver en pæn fejlbesked). Med en tidszone, fx `--start "2026-12-09T09:00+01:00"`, ender kommandoen i en traceback: `TypeError: can't compare offset-naive and offset-aware datetimes` fra `conflicts()`. Ros fundet – det er præcis den slags uoverensstemmelse med resten af kodebasen, AI-kode ofte har.
- Ugyldige værdier (`--weeks 0` eller negativ) giver ingen bookinger og ingen fejl – i familie med PR-2.

## Et godt resultat
- Deltageren finder mindst tre problemer, som README'en og tjekket kræver – helst alle tre plantede, ellers to af dem plus et af de ekstra fund ovenfor – og ser, at PR-1 og PR-3 hænger sammen: den dårlige test er grunden til, at korrekthedsfejlen slap igennem "grønne tests".
- Review-kommentarer, der forklarer *hvorfor*, fx:
  - *"`range(1, weeks)` booker ikke startugen og giver weeks-1 bookinger. Forventet: weeks bookinger fra og med start. Tilføj en test, der tjekker både antal og datoer."*
  - *"At sluge BookingError skjuler konflikter for brugeren. Enten fejl samlet, eller rapportér hvilke uger der ikke kunne bookes."*
  - *"Testen asserter kun, at listen ikke er tom. Den bør tjekke antal, datoer og konflikt-tilfældet."*
- Deltageren retter **ikke** koden (det var ikke opgaven) og kan forklare, at review handler om at pege præcist, ikke at overtage.

## Tjekket (`tjek/tjek_e10.py`)
Deltagerne kører tjekket til sidst (se README) fra projektmappen, hvor `REVIEW.md` ligger. Det er planens "afkrydsningsliste": et review kan ikke måles af et program, så tjekket er groft og ærligt om det.
- **Del 1 (form):** `REVIEW.md` har en overskrift "Kommentarer" med mindst 2 kommentarer (underoverskrifter, listepunkter eller afsnit), der nævner en af patchens filer (`booking.py`, `cli.py`, `test_weekly.py`) og en linje (`linje 126`, `booking.py:126` ...).
- **Del 2 (indhold):** leder efter nøgleord for hvert plantet problem – PR-1 (`range(1`, off-by-one, første uge, "fik 3" ...), PR-2 (`except BookingError`, sluger, lydløst, uden besked, ukendt lokale ...), PR-3 (`assert created`, ikke-tom, beviser intet ...) – og for de to ekstra fund (`local_datetime`/tidszone, `--weeks 0`). Bestå kræver mindst tre i alt, som README'en. Listen viser problemerne ved README'ens hint-titler, ikke ved facit, så en deltager, der kører tjekket tidligt, får en retning, ikke svaret.
- **"Husk"-linjer (ikke bestå):** overskriften "Noter", 2–4 kommentarer og et "hvorfor/fordi" i teksten.
- Fanger **ikke**: om kommentarerne er rigtige, præcise og venlige. Et review, der nævner `range(1, weeks)` for at rose det, tæller med, og et godt fund med uventede ord tæller ikke. Brug resultatet som afkrydsning, når du går rundt – ikke som karakter – og læs `REVIEW.md`.
- `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler uden `REVIEW.md` og på et review med rigtig form, men kun stilkommentarer, og består på de tre kommentarer fra "Et godt resultat".

## Typiske fejl
- Deltageren stoler på de grønne tests og godkender PR'en. Det er netop fælden – brug det i opsamlingen.
- Man går direkte til agenten og beder den "fixe" i stedet for selv at læse diffen først. Pointen er at træne det menneskelige review; agenten er assistent.
- Kun PR-1 findes (den er nemmest). Spørg: "Hvad med konflikter? Og beviser testen egentlig noget?"
- Review-agenten (ekstraopgaven) bruges som facit eller får lov at rette. Den har ingen Edit/Write, men Bash kan stadig ændre filer – derfor manual mode. Med `model: haiku` overser den typisk mere end med `sonnet`; det er en god sammenligning, hvis der er tid.
- `/code-review` bruges som facit. Den er et godt supplement, men kan misse den slugte fejl og den svage test – sammenlign bevidst.
- `/code-review` køres uden mål på review-branchen. Branchen har ingen upstream, så det er uklart, hvad den sammenligner med – brug `/code-review HEAD~1..HEAD` som i README'en.
- Deltageren har ikke committet sit arbejde før punkt 1. `git add lokalebooking tests` holder `.claude/` ude af PR'en, men ucommittede ændringer i `lokalebooking/` fra E03–E09 forhindrer `git switch` (eller følger med). Bed dem committe først, som punkt 1 siger.
- `REVIEW.md` dukker op i `git status`. `sample-project/.gitignore` har en regel for den, men en deltager, der tog `start`-tagget i E01 før reglen kom til, mangler den. Filen skal ikke committes: læg `REVIEW.md` i deres `.gitignore`, eller undgå `git add -A` på review-branchen.

## Instruktørtips
- Tiden er stram med ventetid på agenten (reelt ca. 15 min arbejde, når gennemgangen er trukket fra). Derfor er punkt 5 (agentens review) valgfrit fra start: README'en siger "spring over efter 10 min" – egne afprøvninger (punkt 4) og kommentarerne (punkt 6) er kernen. Tag tid på øvelsen ved gen-tjekket før næste hold.
- Patchen er verificeret: `git apply --check` går rent mod en frisk kopi, og `python -m pytest` er grøn efter (61 tests). Hver deltager arbejder i sin egen kopi (fra E01), så en branch + `git apply` er sikkert.
- **Branchen skal starte fra `start`** (tagget fra E01). Lagt oven på deltagerens egne ændringer fejler patchen: en `find`-kommando fra E03 i `cli.py` eller en ny import fra E06 i `booking.py` giver "patch does not apply", og `--3way` redder det ikke. `python instructor/tjek_plantede_fejl.py` afprøver netop denne vej.
- Mangler tagget, finder deltageren commit'en "Udgangspunkt" med `git log --oneline` og bruger dens hash. Fra `start` er datafilen også den oprindelige, så PR-2-eksemplet med Kronborg (booking #4) virker, selv om deltageren har ændret data undervejs.
- Deltagerne skriver noter og review-kommentarer i `REVIEW.md` i projektmappen (gitignoreret). Kig i den, når du går rundt efter 8 min – den viser, hvor langt de er, og om kommentarerne har filnavn, linje og *hvorfor*. Den bliver liggende efter "Ryd op".
- Hav den fulde sti til patchen klar. Afprøvet 2026-10-26 i PowerShell 7.6 (og Windows PowerShell 5.1) fra en frisk Windows-klon (CRLF): hele forløbet – apply, tests, `book-weekly`, `git restore`, oprydning – virker.
- `--whitespace=nowarn` er med, fordi en Windows-klon giver patchen CRLF-linjeskift. Uden flaget lykkes `git apply` stadig, men skriver ~27 advarsler om "trailing whitespace", som skræmmer deltagerne.
- Øvelsen er den åbne i M5 (niveau 3 af 3): deltagerne vælger selv deres afprøvninger. De konkrete kommandoer står som hints i README. Gå rundt efter 8 min – har nogen ikke prøvet `book-weekly` endnu, så peg på hint 1.
- I gennemgangen: kør `book-weekly`-kommandoen fra hint 1 på storskærm, så "bad om 4, fik 3" bliver konkret.
- Kobl til harness engineering: den egentlige fejl var ikke koden, men at feedback-loopet (testen) var tomt. Gode tests er det, der gør agent-genereret kode til at stole på.
