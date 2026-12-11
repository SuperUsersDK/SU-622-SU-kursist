# E04 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26 (øvelsen bruger ingen versionsspecifikke funktioner). Omskrevet til åben form 2026-11-19: deltagerne får fejlrapport, rammer og succeskriterier og styrer selv arbejdsgangen; den tidligere trin-for-trin-opskrift står nu som hints under "Hvis du sidder fast".

## Årsag (BUG-1)
`BookingService.conflicts()` i `lokalebooking/booking.py` tjekker kun, om den nye **starttid** ligger inden i en eksisterende booking:

```python
b.start <= start < b.end
```

Korrekt overlap for halvåbne intervaller [start, end):

```python
start < b.end and b.start < end
```

## Et godt resultat
Der er ikke én rigtig prompt. Et godt forløb har den rækkefølge, M3 underviser i, uanset ordlyden:

1. **Reproduktion før rettelse.** Deltageren beder om en test (ikke en rettelse), ser den fejle, og tjekker, at den fejler, fordi bookingen *accepteres* – ikke pga. en importfejl eller forkert fixture.
2. **Årsag med evidens.** Agenten peger på linjen i `conflicts()` og forklarer, hvilke tilfælde den misser. Gode deltagere spørger selv om de andre overlap-tilfælde, før rettelsen.
3. **Lille rettelse.** Én linje i `conflicts()`. Ingen ændringer i eksisterende tests.
4. **Bevis.** Hele suiten er grøn, og diffen kan forklares.

Eksempel på regressionstest:

```python
def test_rejects_booking_that_starts_before_and_ends_inside(service):
    with pytest.raises(BookingError):
        service.create_booking(room_id="large", title="Dev", organizer="Team",
                               start=datetime(2026, 12, 9, 8, 30),
                               end=datetime(2026, 12, 9, 10, 0), attendees=4)
```

- Tests for: starter før/slutter inden i, omslutter helt, ligger helt inden i, og "rører kun" (10:00/10:00 er tilladt). Gerne parametriseret (`pytest.mark.parametrize`).
- Commit-besked, der nævner #4711.

Mange deltagere når det hele på 15–20 min, fordi rettelsen er én linje; tiden går med at få testen rigtig og læse diffen. Det er det, øvelsen træner.

## Ekstraopgaven (BUG-2)
`create_booking` bruger `attendees >= room.capacity`. Skal være `attendees > room.capacity`. Test: 6 deltagere i Frederiksborg (6 pladser) skal lykkes, 7 skal afvises.

## Tjekket (`tjek/tjek_e04.py`)
Deltagerne kører tjekket til sidst (se README). Det bygger sine egne data (Kronborg 09:00–11:00, som i sagen) og afprøver otte tilfælde direkte mod `create_booking()`: fire overlap-former, præcis samme tid og tre tilladte (rører kun forfra og bagfra, samme tid i et andet lokale). Det er derfor uafhængigt af, hvordan deltageren promptede, og af hvilke tests agenten skrev.
- Fanger: manglende rettelse, en rettelse der kun dækker sagens tilfælde, og en for bred rettelse (`<=`).
- Fanger **ikke**: om deltageren har *set* testen fejle først, eller om diffen er forstået. Det er "Husk"-linjerne (regressionstest tilføjet, eksisterende tests urørte, commit nævner #4711) og dit spørgsmål i gennemgangen.
- `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler på det uændrede projekt og på en for bred rettelse, og består på den rigtige.

## Typiske fejl
- **Agenten retter med det samme** uden at reproducere – den åbne form gør det mere sandsynligt end før. Spørg: "Hvordan ved du, at det var fejlen? Har du set testen fejle?" Lad deltageren `git restore` og starte med testen. Manual mode gør det let at afvise rettelsen.
- **Testen fejler af den forkerte grund** (importfejl, forkert `room_id`, forkert fixture), og deltageren tror, den reproducerer fejlen. Spørg, hvad fejlbeskeden siger.
- Testen kører mod `data/bookings.json` via CLI'en i stedet for at bruge `service`-fixturen, så data-filen ændres. Tjek `git status`.
- Rettelsen bliver for bred: `start <= b.end` gør, at bookinger der kun rører hinanden afvises. Det er derfor "rører kun"-testen er med i succeskriterierne.
- Agenten "retter" eksisterende tests, så de passer til koden, i stedet for omvendt.
- Kun det tilfælde, sagen nævner, bliver testet. "Omslutter helt" (08:00–12:00) mangler. Spørg: "Hvilke andre måder kan to intervaller overlappe på?"
- Deltageren læser ikke diffen og kan ikke forklare den. Bed dem forklare den for sidemanden.
- Deltageren bliver ved med at "redde" en session, der kører i ring (samme fejl for tredje gang, eller agenten vil ændre testen). Det er M3-målet "vide hvornår du skal stoppe og starte forfra": Esc, rul tilbage, `/clear`, og en ny prompt med det, de nu ved (fx "overlap-tjekket i `conflicts()` fanger kun nye bookinger, der starter inde i en eksisterende"). Spørg i gennemgangen, hvem der startede forfra – og om det var hurtigere.

## Instruktørtips
- Sig ved start: "Ingen opskrift i dag – brug de tre trin fra sliden. Sidder I fast, så læs ét hint ad gangen."
- Gå rundt efter 5 min: hvem har en fejlende test? Dem, der allerede har en rettelse uden test, er dem, du skal hjælpe først.
- Tegn de fire overlap-situationer på tavlen (før/inden i, omslutter, inden i, inden i/efter), når de første når til årsagen.
- Hvis nogen allerede fandt fejlen i E03: lad dem tage ekstraopgaven direkte (uden hints).
  Vil de hellere opleve fejlsøgningen: `git stash -u` (gem evt. ændringer) og `git switch -c e04 start` giver projektet
  med fejlen igen på en ny branch. Bagefter: `git switch -` tilbage (og `git stash pop` – kun hvis stash gemte noget, ellers henter den en ældre stash).
