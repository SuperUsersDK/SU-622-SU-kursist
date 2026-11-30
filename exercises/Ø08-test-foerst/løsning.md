# Ø08 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-11-21, Claude Code 2.1.330 (øvelsen bruger ingen versionsspecifikke funktioner).
Del B (4-timers-reglen) er afprøvet i en kopi af projektet 2026-11-21: testen for afvisning er rød før og grøn efter,
og ingen eksisterende test går i stykker (ingen bookinger i `data/` eller testene varer over 4 timer).

## Hvad øvelsen afdækker (GAP-1 og BUG-2)
Projektet har ca. 60 grønne tests, så "testene er grønne" føles trygt. Men `tests/test_booking.py` dækker kun glad sti (opret, gem, aflys, list, samme starttid, slut før start). Der er **ingen** tests for kapacitet, åbningstider eller weekend. Skriver man testen for kapacitet først, afslører den samtidig **BUG-2**: `create_booking` bruger `attendees >= room.capacity`, så et lokale ikke kan fyldes helt.

Hvis BUG-2 allerede blev rettet (Ø03 eller Ø04's ekstraopgave), er del A's tests grønne fra start. Det er i orden – de er
stadig et værn. **Del B** sikrer, at alle oplever rød → grøn: 4-timers-reglen findes ikke i koden, så testen for
afvisning *skal* fejle, før reglen er implementeret.

## Et godt resultat
- Nye tests, der fejlede før og er grønne efter, fx parametriseret:
  ```python
  import pytest
  from datetime import datetime
  from lokalebooking.booking import BookingError

  @pytest.mark.parametrize("attendees,ok", [(1, True), (4, True), (5, False)])
  def test_capacity_limit(service, attendees, ok):
      make = lambda: service.create_booking(
          room_id="small", title="T", organizer="X",
          start=datetime(2026, 12, 11, 9, 0), end=datetime(2026, 12, 11, 10, 0),
          attendees=attendees)
      if ok:
          assert make().attendees == attendees
      else:
          with pytest.raises(BookingError):
              make()
  ```
  (`small` har 4 pladser i test-fixturen; se `tests/conftest.py`.)
- Rettelsen i koden er lille (`>=` → `>` for BUG-2) og dækket af testen.
- Del B: tests for grænsen (præcis 4 timer ok, 4 timer og 1 minut afvist), fx:
  ```python
  def test_longer_than_four_hours_is_rejected(service):
      with pytest.raises(BookingError):
          service.create_booking(room_id="small", title="T", organizer="X",
                                 start=datetime(2026, 12, 11, 8, 0),
                                 end=datetime(2026, 12, 11, 12, 1), attendees=2)
  ```
  og en lille implementering i `create_booking`, fx `MAX_DURATION = timedelta(hours=4)` og
  `if end - start > MAX_DURATION: raise BookingError(...)`.
- Flere små commits: "test: kapacitetsgrænse", "fix: tillad fuldt lokale", osv.

## Typiske fejl
- Agenten retter **testen**, så den passer til den fejlbehæftede kode, i stedet for omvendt. Giv eksplicit besked: "ret koden, ikke testene", og reviewer diffen.
- Testene køres mod `data/*.json` i stedet for `service`-fixturen, så datafilen ændres. Tjek `git status`. Brug fixturen fra `conftest.py`.
- Én stor commit til sidst. Pointen er netop de små, grønne skridt – det er dem, der gør agentens arbejde til at overskue og reviewe.
- Testen i del B er grøn fra start: den tester noget andet end reglen (fx en booking på præcis 4 timer) eller
  kalder ikke `create_booking`. Pointen med test-først er at se den fejle – en test, der aldrig har været rød, har
  ikke bevist noget.
- Agenten implementerer reglen sammen med testene i ét hug. Afvis ændringen i produktionskoden (manual mode) og bed
  om testene alene.
- Grænsen implementeres forkert (`>=` i stedet for `>`), så præcis 4 timer afvises – samme slags fejl som BUG-2.
- Weekend-test med forkert dato: 12. december 2026 er en lørdag, 13. en søndag; 11. december er en fredag (hverdag).

## Instruktørtips
- Knyt an til M5-oplægget: en test er den billigste, mest præcise feedback, agenten kan få. "Grøn" er et mål, den selv kan tjekke.
- Lad et par deltagere vise deres parametriserede test i plenum.
- Pas på tiden: del B er det vigtigste. Løber del A over 15 min, så gå videre til B.
