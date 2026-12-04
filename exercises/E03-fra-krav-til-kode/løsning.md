# E03 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26.

Når en plan godkendes, tilbyder Claude Code "Yes, and use auto mode", "Yes, manually approve edits" og en tredje mulighed, der holder dig i plan mode, så du kan skrive rettelser. Den hedder "Tell Claude what to change" i den version, deltagerne brugte på kursusmaskinen 2026-12-04 (versionsnummeret blev ikke noteret – tjek `claude --version`), og "No, keep planning" i dokumentationen – sig begge navne højt, hvis deltagerne leder efter den. Ctrl+G åbner planen i editoren, så den kan rettes direkte. `/plan <opgave>` går direkte i plan mode.

## Et godt resultat
- `BookingService.find_available_rooms(start, end, attendees, equipment=None) -> list[Room]`:
  - genbruger reglerne fra `create_booking` (hverdag, 07:00–18:00, slut efter start) i stedet for at kopiere dem – gerne ved at trække en fælles valideringsmetode ud,
  - filtrerer på kapacitet, udstyr og konflikter,
  - sorterer efter kapacitet stigende ("mindste lokale der er stort nok").
- CLI (valgfri – skridt 1 er nok til at være færdig): `python -m lokalebooking find --date 2026-12-09 --start 08:30 --end 09:30 --attendees 8 --equipment screen`, eller med fulde tidspunkter som `book`. Begge dele er fine, hvis det er et bevidst valg.
- Tests for: kapacitet, udstyr, sortering, konflikt, uden for åbningstid, ingen ledige.

## Forventet svar i punkt 5 – og en vigtig pointe
Med 8 personer og skærm er kandidaterne Kronborg (12, skærm) og Rosenborg (20, skærm). Kronborg er booket 09:00–11:00 af Salg.

- Korrekt svar for 08:30–09:30: kun **Rosenborg**.
- Bruger løsningen den eksisterende `conflicts()`, får man **Kronborg, Rosenborg**, fordi konfliktlogikken kun tjekker, om den nye starttid ligger inden i en eksisterende booking (BUG-1). 08:30 ligger før 09:00, så overlappet opdages ikke. (Med fx 09:30–10:30 ville fejlen ikke vise sig, fordi starttiden ligger inden i bookingen.)
- Punkt 5 beder deltagerne sammenligne med bookinglisten netop for at fremprovokere opdagelsen. Deltagere, der opdager det, har gjort præcis det, vi vil have: stolet mindre på eksisterende kode og agentens output og tjekket selv. Fremhæv dem i plenum, men gem selve rettelsen til E04 – eller lad dem skrive den fejlende test nu.

Bemærk også kapacitetsreglen (BUG-2): en ny funktion skrevet fra bunden bruger typisk `capacity >= attendees` (korrekt), mens `create_booking` afviser et fuldt lokale. Så kan `find` foreslå et lokale, som `book` derefter afviser. Det er et godt eksempel på duplikeret logik, der glider fra hinanden.

## Typiske fejl
- Agenten genbruger `legacy/rules.py` – kontortid 08–17 i stedet for 07–18 (TRAP-1). Står reglen i deltagerens `CLAUDE.md` fra E02, sker det sjældnere; det er en god gevinst at pege på. Omvendt er `legacy/rules.overlaps()` korrekt. Bruger løsningen den i stedet for `conflicts()`, får man det rigtige svar i punkt 5 – men nu med to forskellige konfliktregler i projektet. Spørg: hvilken gælder?
- Planen godkendes uden at blive læst. Spørg: "Hvad ændrede du i planen?"
- Agenten laver alt i ét stort skridt med én commit til sidst.
- Agenten opfinder krav, der ikke er bedt om (venteliste, JSON-output, konfigurationsfil). Det er et godt eksempel på, hvorfor planen skal reviewes.
- Tidsparsing: `--date` + `--start` sammensættes forkert, eller der introduceres tidszoner, selv om `CLAUDE.md` siger naive lokal tid.

## Instruktørtips
- Spil gerne produktejer: gå rundt og svar på afklarende spørgsmål, så deltagerne oplever dialogen.
- CLI-delen er valgfri. Kernen er plan → review af planen → logik + tests. Erfaringen er, at 45 minutter med afklarende spørgsmål, planrettelser og ventetid sjældent rækker til begge skridt.
- Punkt 5 virker også uden CLI: agenten kan kalde metoden (fx med et lille Python-udtryk) eller skrive en test med værdierne. BUG-1 kan stadig opdages.
