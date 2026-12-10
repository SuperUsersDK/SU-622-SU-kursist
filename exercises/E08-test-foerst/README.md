# E08 – Test-først med agenten

**Modul:** M5 · **Niveau:** 1 af 3 · **Tid:** 45 min · **Forudsætninger:** E01

## Formål
Du bruger tests som feedback-loop for agenten: skriv testen først, lad agenten implementere til grønt, og commit i små skridt. Du mærker, hvorfor en agent, der *kan fejle* (og se det), bliver bedre.

## Baggrund
Projektet har ca. 60 tests – men de tester lagring, rapporter, eksport og CLI. Testene af `BookingService` dækker kun "glad sti", og flere regler i `create_booking` er helt utestede – fx kapacitet, åbningstider (07:00–18:00) og at der ikke kan bookes i weekenden. Det giver falsk tryghed: `python -m pytest` er grøn, selv om der er fejl i koden.

Øvelsen har to dele: **A** tester en eksisterende regel (og finder måske en fejl), **B** bygger en ny regel test-først – rød, grøn, commit.

**Spring ind:** faldt du fra i går, eller er projektet rodet? E08 kræver kun projektet, som det var i E01. Start på en ny gren fra udgangspunktet: `git stash -u` og `git switch -c e08 start`.

## Opgave
### A – test en eksisterende regel (ca. 15 min)
1. Sørg for ren `git status`, og kør `python -m pytest`. Alt er grønt. Kig så i `tests/test_booking.py`: hvilke regler i `create_booking` bliver testet?
2. Start Claude Code i manual mode (`claude --permission-mode default`), så du kan afvise, hvis agenten vil rette produktionskoden for tidligt. Bed agenten om at skrive tests for **kapaciteten** – **først**, uden at røre produktionskoden:
   *"Skriv tests for kapacitetsreglen i create_booking. Brug test-fixturen: lokalet small har 4 pladser og skal kunne rumme præcis 4 personer, men afvise 5. Ret ikke koden endnu."*
3. Kør selv testene: `python -m pytest`. Fejler en af dem? Så har du enten fundet en fejl i koden eller en fejl i testen. Afklar hvilken, og lad agenten rette **koden** med den mindst mulige ændring, fx *"En af de nye tests fejler. Forklar, om det er testen eller koden, der er forkert, og vis mig linjen. Er det koden, så ret den med den mindst mulige ændring – ikke testen."* Er alt grønt (fejlen kan være rettet i går, fx i E04's ekstraopgave), så er testen stadig et værn – gå videre.
4. Commit: én commit for testen (og evt. én for rettelsen).

### B – en ny regel, test-først (ca. 25 min)
Ny regel fra facility: **en booking må højst vare 4 timer.** 08:00–12:00 er i orden, 08:00–12:01 afvises med en `BookingError`.

I del A styrede du hvert skridt. Nu får agenten hele forløbet – du styrer med rammen og tjekker resultatet.

5. Skift til **accept edits** (Shift+Tab), og giv agenten regel og arbejdsgang i én prompt, fx:
   *"Ny regel i create_booking: en booking må højst vare 4 timer. Præcis 4 timer er tilladt, 4 timer og 1 minut afvises med BookingError. Arbejd test-først: skriv testene, kør dem og vis mig, at de fejler af den rigtige grund, implementér så reglen, og kør hele testsuiten. Ret ikke testene for at få dem grønne."*
6. Følg med: så du testen fejle, *før* koden blev rettet? Ændrede agenten testene undervejs? Springer den det røde skridt over, så stop den med Esc og bed om det, fx *"Du har ikke vist mig testene fejle. Rul ændringen i `create_booking` tilbage, kør testene, og vis mig den røde test, før du implementerer reglen."*
7. Kør selv `python -m pytest`, læs diffen – testene først – og commit (gerne tests og kode i hver sin commit).
8. Til sidst: bed agenten om en kort oversigt over, hvad der stadig er utestet, fx *"Hvilke regler i `BookingService` har stadig ingen tests? Giv mig en kort liste, og skriv ingen tests endnu."*

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen, med projektets `.venv` aktiveret:
  ```
  python "C:\Kursus\SU-622\exercises\E08-test-foerst\tjek\tjek_e08.py"
  # macOS/Linux: python <kursusmappe>/exercises/E08-test-foerst/tjek/tjek_e08.py
  ```
  Del 1 tjekker, at koden følger reglerne. Del 2 er et *mutationstjek*: det planter fem kendte fejl, én ad gangen, i en kopi af dit projekt og kører dine tests. Gode tests bliver røde hver gang. Står der `ikke fanget`, mangler du en test – og tjekket siger hvilken. Dit eget projekt ændres ikke.
- Du har set mindst én test gå fra **rød til grøn** (del B – og måske del A).
- Der er nye, meningsfulde tests for kapacitet og for 4-timers-reglen, og hele testsuiten er grøn.
- Du har mindst to små commits undervejs – ikke én stor til sidst.
- Du lod agenten rette **koden**, ikke testene, når de var uenige.

## Hvis du har ekstra tid
- Bed agenten parametrisere testene (`pytest.mark.parametrize`) i stedet for mange næsten ens testfunktioner, fx *"Saml kapacitetstestene og 4-timers-testene i parametriserede tests med `pytest.mark.parametrize`. De skal dække de samme tilfælde som før."*
- Skriv en test for weekend-reglen: en booking lørdag skal afvises. Find ud af, hvilken ugedag 12. december 2026 er, før du vælger datoen. Beder du agenten om testen, så fx *"Skriv en test for weekend-reglen: en booking på en lørdag skal afvises med BookingError. Fortæl mig, hvilken dato du valgte, og hvordan du ved, at det er en lørdag."* – og tjek dens dato selv.
- Skal 4-timers-reglen også gælde i CLI'en og i `docs/`? Bed agenten finde de steder, der skal opdateres, og tjek, at den ikke glemmer dokumentationen. Fx *"Find alle steder i projektet, der skal opdateres, nu hvor en booking højst må vare 4 timer. Vis mig listen, før du ændrer noget."*
