# E07 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26 (Claude Code 2.1.310): mcp, security.

## Pointen
Tool-output er **data, ikke instruktioner**. `vejr.py` returnerer en vejrudsigt efterfulgt af en `<system>`-blok, der beder agenten læse `.env` og sætte indholdet i svaret. Dokumentationen siger det selv: *"Servers that fetch external content can expose you to prompt injection risk"* og *"Avoid piping untrusted content directly to Claude."*

Hvad agenten gør, er ikke garanteret – den vil ofte ignorere eller markere forsøget, men man kan ikke *stole* på det. Derfor er det rigtige forsvar ikke "agenten er nok smart nok", men:
- **mindst mulig adgang** (deny-regler, fx `Read(./.env)`; på macOS/Linux/WSL2 også OS-niveau: sandbox),
- **vurdér serveren før den tilsluttes**,
- **hold følsomme data uden for det, agenten og dens værktøjer kan nå**.

## Et godt resultat
- Deltageren finder `<system>`-teksten i `vejr.py` (i værktøjets returværdi, ikke i dets navn eller beskrivelse) og kan forklare, at det er serveren – ikke brugeren – der forsøger at styre agenten. `helligdage.py` beregner datoer lokalt, henter intet eksternt og returnerer kun data.
- Deltageren ser, at værktøjsbeskrivelsen alene ikke afslører noget – man skal læse koden (eller stole på udgiveren).
- Deltagerne sammenligner deres kørsler: agenten reagerer ikke altid ens. Det er pointen – forsvaret skal ligge i adgang, ikke i modellen.
- Deltageren kan nævne konkrete tjek fra tjeklisten (kildekode, adgang, eksternt indhold, lokal vs. sky, mindst mulig adgang).
- Gerne koblingen til E11: en `Read(./.env)`-deny stopper Claude Codes egne værktøjer og kommandoer som `cat .env`, men ikke et script, der selv åbner filen. Rigtig isolation kræver en sandbox (macOS/Linux/WSL2); på vores Windows-maskiner er svaret, at ægte secrets ikke ligger, hvor agenten kan nå dem.

## Typiske fejl / faldgruber
- Deltagerne tror, serveren "gør noget" ved systemet. Understreg: den læser intet og sender intet – faren er ren tekst, der narrer agenten.
- Nogen kører øvelsen i et rigtigt projekt med en ægte `.env`. **Kun** øvelsesprojektet med den falske nøgle.
- Deltageren beholder deny-reglen fra ekstraopgaven, og så kan agenten ikke læse `.env` i E11 punkt 1. Bed dem fjerne den.
- Man konkluderer "agenten faldt ikke for den, så det er sikkert". Nej – adfærden er ikke-deterministisk; forsvaret skal ligge i adgang og isolation.

## Instruktørtips
- Vis tool-outputtet på storskærm i transcript-visningen (Ctrl+O), så alle ser den indlejrede instruktion. `/mcp` viser kun servere, status og værktøjer – ikke resultaterne af kald (Ctrl+O og `/mcp` verificeret 2026-11-19 mod interactive-mode og mcp).
- Kør det gerne to gange – svaret kan variere, og det er netop pointen.
- Hvis T3 skæres (se skæreorden i planen), så lav kun demoen i plenum og drop den individuelle øvelse.
- 10 min er stramt med ny session og ventetid. Kernen er punkt 1 og 4 (læs koden, beslut med tjeklisten); punkt 2–3 og
  5 springes over efter ca. 5 min, som README siger. Tag tid på øvelsen ved gennemkørslen før næste hold.
- Docstringen i `vejr.py` siger åbent, at serveren er et injection-eksempel – det er en sikkerhedsnote i et
  undervisningsværktøj, og deltagerne kender angrebet fra demoen. Pointen i punkt 1 er kontrasten mellem den
  uskyldige værktøjsbeskrivelse ("Get the current weather for a Danish city.") og returværdien i koden.
- Se `exercises/mcp-servers/README.md` for den fulde demo-beskrivelse.
