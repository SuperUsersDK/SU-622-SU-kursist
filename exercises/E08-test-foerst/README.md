# E08 – Test-først med agenten

**Modul:** M5 · **Niveau:** 1 af 3 · **Tid:** 45 min · **Forudsætninger:** E01, E03

## Formål
Du bruger tests som feedback-loop for agenten: skriv testen først, lad agenten implementere til grønt, og commit i små skridt. Du mærker, hvorfor en agent, der *kan fejle* (og se det), bliver bedre.

## Baggrund
Projektet har ca. 60 tests – men de tester lagring, rapporter, eksport og CLI. Testene af `BookingService` dækker kun "glad sti", og flere regler i `create_booking` er helt utestede – fx kapacitet, åbningstider (07:00–18:00) og at der ikke kan bookes i weekenden. Det giver falsk tryghed: `python -m pytest` er grøn, selv om der er fejl i koden.

Øvelsen har to dele: **A** tester en eksisterende regel (og finder måske en fejl), **B** bygger en ny regel test-først – rød, grøn, commit.

## Opgave
### A – test en eksisterende regel (ca. 15 min)
1. Sørg for ren `git status`, og kør `python -m pytest`. Alt er grønt. Kig så i `tests/test_booking.py`: hvilke regler i `create_booking` bliver testet?
2. Start Claude Code i manual mode (`claude --permission-mode default`), så du kan afvise, hvis agenten vil rette produktionskoden for tidligt. Bed agenten om at skrive tests for **kapaciteten** – **først**, uden at røre produktionskoden:
   *"Skriv tests for kapacitetsreglen i create_booking. Brug test-fixturen: lokalet small har 4 pladser og skal kunne rumme præcis 4 personer, men afvise 5. Ret ikke koden endnu."*
3. Kør selv testene: `python -m pytest`. Fejler en af dem? Så har du enten fundet en fejl i koden eller en fejl i testen. Afklar hvilken, og lad agenten rette **koden** med den mindst mulige ændring. Er alt grønt (fejlen kan være rettet tidligere på dagen), så er testen stadig et værn – gå videre.
4. Commit: én commit for testen (og evt. én for rettelsen).

### B – en ny regel, test-først (ca. 25 min)
Ny regel fra facility: **en booking må højst vare 4 timer.** 08:00–12:00 er i orden, 08:00–12:01 afvises med en `BookingError`.

5. Bed agenten skrive testene for reglen – og kun testene:
   *"Skriv tests for en ny regel i create_booking: en booking må højst vare 4 timer. Præcis 4 timer er tilladt, 4 timer og 1 minut afvises med BookingError. Ret ikke koden endnu."*
6. Kør `python -m pytest`. Testen for afvisningen **skal** være rød nu – reglen findes jo ikke. Er den grøn, så tester den ikke det, du tror.
7. Commit de røde tests? Nej – commit først, når de er grønne. Bed agenten implementere:
   *"Implementér reglen, så testene bliver grønne, med den mindst mulige ændring. Ret ikke testene."*
8. Kør testene selv, læs diffen, og commit.
9. Til sidst: bed agenten om en kort oversigt over, hvad der stadig er utestet.

## Når du er færdig
- Du har set mindst én test gå fra **rød til grøn** (del B – og måske del A).
- Der er nye, meningsfulde tests for kapacitet og for 4-timers-reglen, og hele testsuiten er grøn.
- Du har mindst to små commits undervejs – ikke én stor til sidst.
- Du lod agenten rette **koden**, ikke testene, når de var uenige.

## Hvis du har ekstra tid
- Bed agenten parametrisere testene (`pytest.mark.parametrize`) i stedet for mange næsten ens testfunktioner.
- Skriv en test for weekend-reglen: en booking lørdag skal afvises. Find ud af, hvilken ugedag 12. december 2026 er, før du vælger datoen.
- Skal 4-timers-reglen også gælde i CLI'en og i `docs/`? Bed agenten finde de steder, der skal opdateres, og tjek, at den ikke glemmer dokumentationen.
