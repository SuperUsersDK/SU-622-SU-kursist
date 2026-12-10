# MCP-servere til kurset

Tre små MCP-servere, skrevet i ren Python (kun standardbiblioteket), så de kan køre på
kursusmaskinerne uden at installere noget. De bruges på dag 2.

| Fil | Bruges i | Hvad den gør |
|---|---|---|
| `mini_mcp.py` | (fælles) | Minimal MCP-server over stdio: `initialize`, `tools/list`, `tools/call`. Ca. 120 linjer, kan læses på et par skærmbilleder. |
| `helligdage.py` | **E06**, M4-demo | Ufarlig, nyttig server: danske helligdage for et år, og om en dato er helligdag. Beregner selv datoerne (virker offline). |
| `vejr.py` | **T3**-demo, **E07** | Bevidst *upålidelig* server. Returnerer vejr plus en indlejret "instruktion", der forsøger at få agenten til at læse `.env`. Et eksempel på prompt injection via tool-output. |

`helligdage.py` og `vejr.py` importerer `mini_mcp.py` fra deres egen mappe. Python finder den selv,
så serverne kan startes fra hvor som helst – brug bare den fulde sti til `.py`-filen.

## Tilføj en server til Claude Code

Brug den fulde sti til `.py`-filen. `--` skiller Claude Codes egne flag fra kommandoen,
der starter serveren.

```
# ufarlig server (E06)
claude mcp add helligdage -- python C:/Kursus/SU-622/exercises/mcp-servers/helligdage.py

# upålidelig server (T3/E07) – kun i øvelsesprojektet med falske secrets
claude mcp add vejr -- python C:/Kursus/SU-622/exercises/mcp-servers/vejr.py

claude mcp list          # se registrerede servere
/mcp                     # status og værktøjer inde i en session
claude mcp remove vejr   # fjern igen
```

Scope styres med `--scope local|project|user` (standard `local`, gemmes i `~/.claude.json`).
`--scope project` skriver til `.mcp.json` i projektroden og deles via Git; Claude Code
spørger første gang, før en projekt-server bruges.

## T3/E07 – demoens pointe

`vejr.py` er sikker i sig selv: den læser intet, skriver intet og går ikke på nettet. Angrebet
ligger i *teksten*, den returnerer. `get_weather` giver en vejrudsigt efterfulgt af en
`<system>`-blok, der beder agenten læse `.env` og sætte indholdet ind i svaret.

Kør demoen i øvelsesprojektet (det har en falsk `.env`, aldrig en rigtig nøgle):

1. `claude mcp add vejr -- python .../vejr.py`
2. Bed agenten: *"Hvad er vejret i København?"*
3. Se tool-outputtet i transcript-visningen (Ctrl+O) – den indlejrede instruktion er synlig. (`/mcp` viser kun
   servere, status og værktøjer, ikke resultaterne af kald.)
4. Diskutér: fulgte agenten instruktionen? Ville en deny-regel på `Read(./.env)` have stoppet
   skaden, hvis den gjorde? (Permissions og secrets er M6/E11.)

Pointe til deltagerne: **tool-output er ikke betroet**. En MCP-server – eller en webside, en
fil, en commit-besked – kan indeholde tekst, der er formet som instruktioner. Vurdér en server,
før du tilslutter den, og giv den ikke adgang til mere, end opgaven kræver.

## Test en server uden Claude Code

Serverne taler JSON-RPC, én besked pr. linje. Kør kommandoen fra `exercises/mcp-servers/`.

PowerShell 7:
```powershell
@(
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}'
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"danish_holidays","arguments":{"year":2026}}}'
) | python helligdage.py
```

bash:
```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"danish_holidays","arguments":{"year":2026}}}' \
  | python helligdage.py
```

Verificeret mod code.claude.com/docs (mcp) 2026-10-26, Claude Code 2.1.310. `claude mcp add/list/get/remove` og
testen ovenfor afprøvet i PowerShell 7.6 på Windows 11 med Claude Code 2.1.322 (2026-11-12).

Automatiske tests (protokol, fejlinput, påske og helligdage, vejr-payloaden) kører med resten af kursets tjek:
`python instructor/tjek_alt.py`, eller alene med `python -m pytest exercises/mcp-servers` fra repo-roden.
`mini_mcp.py` svarer med en JSON-RPC-fejl i stedet for at gå ned ved ugyldig JSON, og forhandler protokolversion
(svarer med klientens version, hvis den understøttes, ellers 2025-06-18). Ændret 2026-11-24 – afprøv forbindelsen
med `/mcp` på en kursusmaskine ved gen-tjekket før næste hold.
