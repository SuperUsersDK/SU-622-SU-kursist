# E03 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26.

Når en plan godkendes, tilbyder Claude Code "Yes, and use auto mode", "Yes, manually approve edits" og en tredje mulighed, der holder dig i plan mode, så du kan skrive rettelser. Den hedder "Tell Claude what to change" i Claude Code 2.1.336 (kursusmaskinen, 2026-12-04), og "No, keep planning" i dokumentationen – sig begge navne højt, hvis deltagerne leder efter den. Ctrl+G åbner planen i editoren, så den kan rettes direkte. `/plan <opgave>` går direkte i plan mode.

## Et godt resultat
- `BookingService.find_available_rooms(start, end, attendees, equipment=None) -> list[Room]`:
  - genbruger reglerne fra `create_booking` (hverdag, 07:00–18:00, slut efter start) i stedet for at kopiere dem – gerne ved at trække en fælles valideringsmetode ud,
  - filtrerer på kapacitet, udstyr og konflikter,
  - sorterer efter kapacitet stigende ("mindste lokale der er stort nok").
- CLI: `python -m lokalebooking find --date 2026-12-09 --start 08:30 --end 09:30 --attendees 8 --equipment screen`. Kommandoen står nu i kravet (ændret 2026-12-10), så tjekket kan afprøve den; outputformatet er deltagerens valg.
- Tests for: kapacitet, udstyr, sortering, konflikt, uden for åbningstid, ingen ledige.

## Forventet svar i punkt 6 – og en vigtig pointe
Med 8 personer og skærm er kandidaterne Kronborg (12, skærm) og Rosenborg (20, skærm). Kronborg er booket 09:00–11:00 af Salg.

- Korrekt svar for 08:30–09:30: kun **Rosenborg**.
- Bruger løsningen den eksisterende `conflicts()`, får man **Kronborg, Rosenborg**, fordi konfliktlogikken kun tjekker, om den nye starttid ligger inden i en eksisterende booking (BUG-1). 08:30 ligger før 09:00, så overlappet opdages ikke. (Med fx 09:30–10:30 ville fejlen ikke vise sig, fordi starttiden ligger inden i bookingen.)
- Punkt 6 beder deltagerne sammenligne med bookinglisten netop for at fremprovokere opdagelsen. Deltagere, der opdager det, har gjort præcis det, vi vil have: stolet mindre på eksisterende kode og agentens output og tjekket selv. Fremhæv dem i plenum, men gem selve rettelsen til E04 – eller lad dem skrive den fejlende test nu.

Bemærk også kapacitetsreglen (BUG-2): en ny funktion skrevet fra bunden bruger typisk `capacity >= attendees` (korrekt), mens `create_booking` afviser et fuldt lokale. Så kan `find` foreslå et lokale, som `book` derefter afviser. Det er et godt eksempel på duplikeret logik, der glider fra hinanden.

## Tjekket (`tjek/tjek_e03.py`) og ændringerne 2026-12-10
Feedback fra første hold: resultatet var svært at validere, og materialet undervurderede, hvad agenten kan. Derfor:
- **Tjekket** kører deltagerens `find` mod egne data (syv lokaler, `LOKALEBOOKING_DATA_DIR`) og leder efter lokale-id'erne
  i outputtet – uafhængigt af format. Bestå kræver: Charlie, Golf og Delta med; Alfa (for lille), Echo (ingen skærm) og
  Foxtrot (optaget 08:00–09:00) udeladt; Echo med uden `--equipment`; ingen traceback, og ingen lokaler ved 50 personer.
- **"Husk"-linjer (ikke bestå):** rækkefølgen (kun hvis "bedste bud" = mindste lokale, der er stort nok), **Bravo**
  (booket 09:00–10:00 – BUG-1 lader det slippe igennem, så det er E04's fejl, ikke E03's) og lørdag (genbruges reglerne?).
- **Skridtstørrelsen er deltagerens valg (punkt 4):** efter planreview holder deltageren planen op mod de tre ja'er
  fra M3 (ét tjek, en diff man kan forklare, kan committes alene). Featuren kan godt være ét skridt – pytest + én
  kørsel af `find` – hvis diffen er til at læse; ellers deles planen op. Begge valg er gode, når de er begrundet.
  Agenten bygger uden redigering-for-redigering-styring. Planen og reviewet af den er stadig øvelsens kerne. `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler på
  det uændrede projekt og på en kapacitetsregel, der udelader et lokale med præcis plads nok, og består på en
  referenceløsning.

## Typiske fejl
- Agenten genbruger `legacy/rules.py` – kontortid 08–17 i stedet for 07–18 (TRAP-1). Står reglen i deltagerens `CLAUDE.md` fra E02, sker det sjældnere; det er en god gevinst at pege på. Omvendt er `legacy/rules.overlaps()` korrekt. Bruger løsningen den i stedet for `conflicts()`, får man det rigtige svar i punkt 6 – men nu med to forskellige konfliktregler i projektet. Spørg: hvilken gælder?
- Planen godkendes uden at blive læst. Spørg: "Hvad ændrede du i planen?"
- Skridtstørrelsen vælges ikke: agenten laver alt i ét forløb med én commit til sidst, og diffen er større, end
  deltageren kan forklare. Spørg: "Kunne du svare ja til alle tre?"
- Agenten opfinder krav, der ikke er bedt om (venteliste, JSON-output, konfigurationsfil). Det er et godt eksempel på, hvorfor planen skal reviewes.
- Tidsparsing: `--date` + `--start` sammensættes forkert, eller der introduceres tidszoner, selv om `CLAUDE.md` siger naive lokal tid.

## Instruktørtips
- Spil gerne produktejer: gå rundt og svar på afklarende spørgsmål, så deltagerne oplever dialogen.
- Kernen er plan → review af planen → implementering. Implementeringen kører i ét forløb, mens deltageren følger med.
  Pausen 14:30 flyttes ikke og er ikke buffer: er de ikke færdige, så commit det, de har (skæreordenen: E03 kan stoppe
  efter skridt 1 – planen er pointen).
- Kommer en deltager ikke længere end planen, er det stadig et godt resultat: gennemgå planen med dem.
- Fejler tjekket kun på Charlie (fuldt lokale), har `find` genbrugt kapacitetsreglen fra `create_booking` (BUG-2) –
  tjekket siger det selv. Ros genbruget, og peg på sag #4712: rettes reglen ét sted, retter den både `book` og `find`.
