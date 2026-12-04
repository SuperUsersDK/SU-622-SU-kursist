# Øvelser – SU-622 Claude Code for udviklere

Alle øvelser bruger øvelsesprojektet i `sample-project/` (lokalebooking). Se `plan/kursusplan.md` for placering i programmet.

Deltagerne skal ikke gøre noget før kurset. Kursusmaterialet (dette repo) ligger på kursusmaskinerne i *kursusmappen* `C:\Kursus\SU-622` – i øvelserne står den som `<kursusmappe>`, og E01 forklarer det og tjekker, at den findes. Kursusmaskinerne har PowerShell 7, Git og Python; Claude Code installeres i starten af E01.

**Kursusnøglen er sat op på forhånd.** Din personlige API-nøgle ligger i `.env` i kursusmappens rod, og Claude Code henter den selv (indstillingen `apiKeyHelper` i `~/.claude/settings.json`) – uanset hvilken mappe du starter `claude` i. Du skal ikke logge ind eller sætte miljøvariabler. Åbn aldrig kursusmappens `.env`, bed ikke agenten læse den, og commit den aldrig. Øvelsesprojektets egen `.env` er noget andet: den indeholder en falsk nøgle til E11.

Øvelserne starter Claude Code i manual mode (`claude --permission-mode default`), så deltagerne ser godkendelserne. Fra v2.1.283 starter interaktive sessioner ellers i auto mode. Bruger en øvelse bevidst en anden mode (E03: plan mode; E05 og E11 punkt 7: accept edits), står det i øvelsen. Verificeret 2026-11-19 mod code.claude.com/docs/en/permission-modes.

**Niveau** er øvelsens plads i modulet (stigende sværhedsgrad, se `KURSUSSTANDARD.md` afsnit 7).

| Øvelse | Titel | Modul | Niveau | Min | Dag |
|---|---|---|---|---|---|
| [E01](E01-kom-i-gang/README.md) | Kom i gang med Claude Code | M1 | 1 af 1 | 40 | 1 |
| [E02](E02-projektinstruktioner/README.md) | Skriv projektinstruktioner | M2 | 1 af 1 | 40 | 1 |
| [E03](E03-fra-krav-til-kode/README.md) | Fra krav til plan til kode | M3 | 1 af 2 | 45 | 1 |
| [E04](E04-fejlsoegning/README.md) | Find og ret en fejl | M3 | 2 af 2 | 25 | 1 |
| [E05](E05-fortryd-og-gendan/README.md) | Fortryd og gendan (tilvalg) | T1 | 1 af 1 | 15 | 1 |
| [E06](E06-skill-og-mcp/README.md) | Byg en skill og tilslut en MCP-server | M4 | 1 af 1 | 45 | 2 |
| [E07](E07-vurder-mcp/README.md) | Vurdér en MCP-server (tilvalg) | T3 | 1 af 1 | 10 | 2 |
| [E08](E08-test-foerst/README.md) | Test-først med agenten | M5 | 1 af 3 | 45 | 2 |
| [E09](E09-hook-tests/README.md) | Lav et hook, der kører tests | M5 | 2 af 3 | 25 | 2 |
| [E10](E10-review/README.md) | Review en AI-genereret pull request | M5 | 3 af 3 | 20 | 2 |
| [E11](E11-permissions-secrets/README.md) | Permissions og secrets | M6 | 1 af 1 | 30 | 2 |

Dag 2-øvelserne bruger desuden MCP-serverne i `exercises/mcp-servers/` (E06, E07). E10 indeholder en
patch (`pr-ugentlige-bookinger.patch`), deltagerne lægger ind med `git apply`.
