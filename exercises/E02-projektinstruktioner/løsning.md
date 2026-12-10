# E02 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26.

## Et godt resultat
En `CLAUDE.md` i stil med denne (ca. 30 linjer er rigeligt):

```markdown
# lokalebooking

CLI til booking af mødelokaler. Python 3.12+, kun standardbiblioteket (pytest til tests).

## Kommandoer
- Kør CLI: `python -m lokalebooking <rooms|bookings|book|cancel>`
- Kør tests: `python -m pytest` (ikke `pytest` direkte)

## Struktur
- `lokalebooking/booking.py` – forretningsregler (BookingService). Ny logik hører hjemme her.
- `lokalebooking/storage.py` – JSON-lagring i `data/`. Intet andet læser filerne direkte.
- `lokalebooking/cli.py` – argparse og output, ingen regler
- Rapporter, eksport, forplejning: `reports.py`, `calendar_export.py`, `catering.py`
- Se `docs/architecture.md` for resten

## Regler
- Alle tider er lokal tid Europe/Copenhagen som naive `datetime` (ingen tzinfo).
- Lokaler kan kun bookes på hverdage mellem 07:00 og 18:00 (konstanterne i `booking.py`).
- `lokalebooking/legacy/` bruges kun af Outlook-importen. Dens regler (kontortid 08–17, intet kapacitetstjek) er
  forældede – genbrug dem aldrig.
- `data/*.json` er fixtures som CLI'en ændrer. Redigér dem ikke i hånden, og kør ikke `book`/`cancel` mod dem for at afprøve noget – skriv en test.
- Ny logik hører hjemme i `BookingService` og skal have en test.
```

## Tjekket (`tjek/tjek_e02.py`)
Deltagerne kører tjekket til sidst (se README). Det læser `CLAUDE.md` i projektets rod (eller `.claude/CLAUDE.md`) og de filer, den importerer med `@` – så `@AGENTS.md` fra punkt 6 tæller med. Bestå kræver det, "Når du er færdig" siger: filen findes, er kort (over 75 linjer er en fejl, 61–75 en "Husk"-linje – README'en siger "ca. 60"), nævner `python -m pytest`, og har reglen om hverdage med tidspunkterne 07 og 18.
- **"Husk"-linjer (ikke bestå):** naive datetimes, `legacy/`, `data/`, `AGENTS.md` uden import, `CLAUDE.md` committet og auto memory slået til igen (`autoMemoryEnabled` i brugerens `settings.json`).
- Fanger **ikke**: om reglerne er formuleret, så agenten følger dem, om agenten faktisk gjorde det bedre i andet forsøg, og punkt 8 (hvilken linje hører hjemme i et hook). Det er nøgleord, ikke forståelse – det er dit spørgsmål i gennemgangen.
- `instructor/tjek_oevelsestjek.py` beviser, at tjekket fejler på det uændrede projekt og på en lang `/init`-agtig fil med bare `pytest`, og består på `CLAUDE.md` ovenfor – også flyttet til `AGENTS.md` med `@AGENTS.md`.

## Typiske fejl
- `/init`-forslaget beholdes uredigeret: langt, beskriver hvad koden allerede viser, og mangler reglerne der ikke står i koden. Pointen er at **skære ned** og **tilføje** det ikke-åbenlyse.
- Instruktionerne bliver en roman. Lange filer følges dårligere og fylder i kontekstvinduet (dokumentationen anbefaler under 200 linjer – her sigter vi langt lavere).
- Både `CLAUDE.md` og `AGENTS.md` findes, men uden `@AGENTS.md`-import. Så ignoreres `AGENTS.md` af Claude Code. Vis det med `/memory`.
- Deltagerne glemmer `/clear` før andet forsøg, så agenten husker første forsøg og sammenligningen bliver uretfærdig.
- Uden `CLAUDE.md` finder agenten ofte `legacy/rules.py`, når den søger efter åbningstider, og bruger 08–17 i `free`. Det er TRAP-1 (`instructor/plantede-fejl.md`) og det bedste argument for at skrive reglerne ned: koden siger to forskellige ting, og kun I ved, hvilken der gælder.
- `free`-kommandoen bruger `datetime.now(timezone.utc)` eller blander aware/naive datetimes – præcis det, reglen om naive lokal tid skal forhindre.

## Instruktørtips
- Reglerne står i selve øvelsen (punkt 5, "mindst disse krav") – deltagerne har ikke adgang til `instructor/plantede-fejl.md`, og noget af det, der skal i `CLAUDE.md`, kan ikke læses ud af koden (at `legacy/` er forældet, og at `data/*.json` ikke redigeres i hånden). De står først i punkt 5, så de ikke påvirker første forsøg. Vil du have mere åbent, så fjern punkterne om regler og giv dem mundtligt ("produktejeren fortæller…").
- Saml 2–3 eksempler på "hvad gjorde agenten bedre i andet forsøg" i plenum.
- Punkt 8 (hvor hører linjen hjemme?) dækker M2-målene "vælge mellem CLAUDE.md, AGENTS.md, regler og hooks" og "gøre
  kodebasen lettere at finde rundt i". Gode svar: "redigér aldrig `data/*.json`" → deny-regel på `Edit(data/**)`
  (altid, ikke vejledning); "kør testene efter ændringer" → hook (E09); "`legacy/rules.py` er forældet" → en
  docstring eller en advarsel øverst i modulet (eller slet det), så agenten ser det, hvor den læser; test-specifikke
  regler → `.claude/rules/` med `paths:`. Er tiden knap, så tag spørgsmålet i gennemgangen i stedet.
- `free`-kommandoen bruger konfliktlogikken med BUG-1. Hvis nogen opdager fejlen her, så gem den til E04.
- Ekstraopgaven med `.claude/rules/tests.md`: en god løsning har `paths:` som YAML-liste (`- "tests/**/*.py"`) og kun test-specifikke regler; testkommandoen bliver i `CLAUDE.md`, fordi den skal kendes i hver session. Reglen indlæses først, når agenten læser eller retter en testfil (docs nævner Read/Write/Edit og `cat`/`head` som udløsere – ikke søgning). Har agenten kun søgt, kender den måske ikke reglen. Typisk fejl: ugyldig YAML i frontmatter, så reglen indlæses, som om den ikke havde `paths`.

## Auto memory og en fair sammenligning
Auto memory er slået til som standard (code.claude.com/docs/en/memory, tjekket 2026-11-21). Uden at slå det fra kan
agenten gemme lektioner fra E01 eller fra første forsøg i `~/.claude/projects/<projekt>/memory/`, og så måler før/efter
ikke CLAUDE.md alene. Øvelsen slår det fra med `/memory` (gemmes som `autoMemoryEnabled` i brugerindstillingerne) og til
igen til sidst – tjek ved gennemgangen, at alle har slået det til igen. Mind også om, at én kørsel af en
ikke-deterministisk agent er svagt bevis: kig efter forskelle, der kan føres tilbage til en bestemt linje i CLAUDE.md.
