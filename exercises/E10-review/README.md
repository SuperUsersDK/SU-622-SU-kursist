# E10 – Review en AI-genereret pull request

**Modul:** M5 · **Niveau:** 3 af 3 · **Tid:** 20 min · **Forudsætninger:** E01

## Formål
Du øver at **kvalitetssikre** kode, en agent har skrevet. Du skal ikke rette noget – du skal læse en diff kritisk og skrive de review-kommentarer, der ville sende den tilbage til forbedring.

## Baggrund
En kollega har bedt en agent tilføje en ny funktion til lokalebooking: **ugentlige bookinger** (book det samme tidsrum hver uge i et antal uger). Agenten lavede en pull request. Den ligger som en patch i denne mappe: `pr-ugentlige-bookinger.patch`. Testene er grønne – men det betyder ikke, at koden er rigtig.

**Spring ind:** E10 kræver kun projektet fra E01 – review-branchen starter alligevel fra `start`. Har du ændringer, du ikke vil committe i punkt 1, så gem dem med `git stash -u` i stedet, og hent dem igen med `git stash pop`, når du har ryddet op.

## Opgave
1. Sørg for ren `git status` i dit lokalebooking-projekt: commit dit arbejde fra E03–E09, også `.claude/` med hooket fra E09 (`git add -A` og `git commit -m "Mit arbejde fra dag 1 og 2"`) – ellers følger det med ind i PR'en og forsvinder, når du rydder op. Læg så "pull requesten" ind på en branch, så det ligner et rigtigt review. Branchen starter fra tagget `start` fra E01 – projektets udgangspunkt – fordi PR'en er lavet mod den version og ikke kan lægges ind oven på dine egne ændringer:
   ```
   git switch -c review-ugentlige-bookinger start
   git apply --whitespace=nowarn C:/Kursus/SU-622/exercises/E10-review/pr-ugentlige-bookinger.patch
   git add lokalebooking tests
   git commit -m "Tilføj ugentlige bookinger (AI-genereret)"
   ```
   Siger Git, at `start` ikke findes, så find commit'en "Udgangspunkt" med `git log --oneline`, og brug dens hash i stedet for `start`.
2. Kør testene: `python -m pytest`. De er grønne. Bliv ikke beroliget af det.
3. Læs diffen som et review – start uden agenten:
   ```
   git show
   ```
   Opret filen `REVIEW.md` i projektmappen, og skriv under overskriften "Noter", hvad funktionen lover, og hvad du vil afprøve for at se, om den holder det. Gør koden det, den lover? Hvad sker der i grænsetilfælde? Siger testen noget, der er værd at stole på?
4. **Afprøv funktionen med dine egne tilfælde.** Find selv ud af, hvordan kommandoen bruges (`python -m lokalebooking book-weekly --help`), og se de eksisterende bookinger (`python -m lokalebooking bookings`). Vælg mindst:
   - ét tilfælde, hvor du på forhånd ved præcis, hvilke bookinger der skal komme ud (antal og datoer), og
   - ét, der rammer en booking, som allerede findes.

   Stemmer resultatet med din forventning? Fik du besked, hvis noget ikke kunne bookes? Sæt datafilen tilbage bagefter, så dine prøver ikke følger med: `git restore data/bookings.json`.
5. *(Valgfrit – spring over, hvis du har brugt mere end 10 min. Punkt 4 og 6 er kernen.)* Nu må du bruge agenten – men som **review-assistent**, ikke som fikser. Start den i manual mode (`claude --permission-mode default`), så du kan afvise, hvis den alligevel vil rette noget:
   *"Review den seneste commit (`git show HEAD`) for fejl og mangler. Ret ikke noget. Peg på korrekthed, fejlhåndtering og om testen faktisk beviser noget."*
6. Skriv 2–4 konkrete review-kommentarer i `REVIEW.md`, under overskriften "Kommentarer" – sådan som du ville skrive dem på en rigtig PR. Tilsammen skal de dække mindst tre problemer; hænger to problemer sammen i samme kode, må de gerne stå i én kommentar. Hver kommentar: filnavn og linje, hvad er galt, hvorfor er det et problem, og hvad bør der ske. Filen står i `.gitignore`, så den hverken kommer med i en commit eller forsvinder, når du skifter branch.

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen (der, hvor `REVIEW.md` ligger):
  ```
  python "C:\Kursus\SU-622\exercises\E10-review\tjek\tjek_e10.py"
  # macOS/Linux: python <kursusmappe>/exercises/E10-review/tjek/tjek_e10.py
  ```
  Del 1 tjekker formen: mindst 2 kommentarer under "Kommentarer" med filnavn og linje. Del 2 er en afkrydsningsliste: den leder efter ord, der viser, at du har beskrevet problemerne, og kræver mindst tre. Et script kan ikke vurdere et review – ser tjekket ikke noget, du har fundet, så vis det til instruktøren.
- Du har fundet mindst **tre** selvstændige problemer, og mindst ét af dem fanger testene ikke.
- `REVIEW.md` har 2–4 kommentarer med filnavn og linje, og de siger *hvad og hvorfor*, ikke bare "ret det".
- Du kan forklare, hvorfor grønne tests ikke var nok her.

## Hvis du sidder fast
Tag ét hint ad gangen.

1. **Tæl og tjek datoer.** Bed om 4 uger fra onsdag 9. december:
   ```
   python -m lokalebooking book-weekly --room rosenborg --title "Ugentlig sync" --organizer Anna --start "2026-12-09 09:00" --end "2026-12-09 09:30" --attendees 3 --weeks 4
   ```
   Hvor mange bookinger blev der? Hvilke datoer?
2. **Ram en eksisterende booking.** Kronborg er optaget onsdag 9. december 09:00–11:00:
   ```
   python -m lokalebooking book-weekly --room kronborg --title "Ugentlig sync" --organizer Anna --start "2026-12-02 09:00" --end "2026-12-02 10:00" --attendees 3 --weeks 3
   ```
   Hvor mange af de tre uger blev booket? Fik du at vide, hvorfor resten manglede?
3. **Testen.** Læs `tests/test_weekly.py`: hvilken fejl i funktionen ville få testen til at fejle?

## Hvis du har ekstra tid
- Prøv det indbyggede `/code-review` på PR'ens commit, og sammenlign med dine egne kommentarer. Fandt den det samme? Giv den commit'en som mål, så du ved præcis, hvad den gennemgår (uden mål tager den hele branchen plus ucommittede ændringer):
  ```
  /code-review HEAD~1..HEAD
  ```
- Lav en review-agent. Opret `.claude/agents/reviewer.md` med:
  ```
  ---
  name: reviewer
  description: Reviews the latest commit for bugs. Never edits files.
  tools: Read, Grep, Glob, Bash
  model: sonnet
  ---
  Run git show HEAD. Look for logic errors, swallowed
  exceptions and tests that don't prove the
  requirement. Report file, line, what and why.
  ```
  Start en ny session, og bed den reviewe ændringen: *"Brug reviewer på min ændring."* Fandt den noget, du og `/code-review` missede – eller omvendt? Hvad kom tilbage i hovedsessionen? (Sliden "En review-agent" kører `git diff` på ucommittede ændringer; her er PR'en committet, så den kører `git show HEAD`.)
- Skriv test-først (som i E08) den test, der *burde* have fanget den mest alvorlige fejl – den skal være rød på PR'en. Med agenten fx: *"Skriv en test, der beviser fejlen fra min første kommentar i REVIEW.md. Den skal være rød på den nuværende kode – ret ikke koden."*

## Ryd op
Gør det til sidst – også ekstraopgaverne bruger review-branchen. Det, du lavede i ekstraopgaverne (en ny test, `.claude/agents/reviewer.md`), skal ikke med tilbage: ellers er din testsuite rød, og hooket fra E09 melder det ved hver ændring i E11.
```
git restore .          # fortryd ændringer i eksisterende filer
git clean -n           # vis nye filer - står der kun dine ekstraopgaver?
git clean -f           # slet dem (vil du beholde reviewer.md, så flyt den først)
git switch -           # tilbage til den branch, du kom fra
git branch -D review-ugentlige-bookinger
```
`REVIEW.md` står i `.gitignore` og bliver liggende, så du stadig har dine kommentarer. Slet den, når du ikke skal bruge dem mere.
