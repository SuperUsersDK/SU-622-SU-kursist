# SU-622 Claude Code for udviklere – snydeark

Alle kommandoer er fra kurset og gennemgået mod code.claude.com/docs 2026-11-30 (Claude Code 2.1.332); et afsnit med
sin egen dato blev derudover tjekket i detaljer den dag.
Claude Code ændrer sig hurtigt – er noget anderledes hos dig, så tjek `/help` og dokumentationen.

## Installation og første session

Kursusmaskinerne har Claude Code på forhånd. Derhjemme eller på arbejdet (ingen administrator nødvendig):

```
irm https://claude.ai/install.ps1 | iex          # Windows (PowerShell 7)
curl -fsSL https://claude.ai/install.sh | bash   # macOS / Linux / WSL
claude --version
claude doctor                                     # når noget ikke virker
```

Den native installer opdaterer sig selv; WinGet og Homebrew gør ikke. På Windows ligger `claude.exe` i
`%USERPROFILE%\.local\bin` – findes `claude` ikke i en ny terminal, så læg den mappe på din PATH.

Kursusmaterialet (øvelser, øvelsesprojekt og snydeark) til din egen maskine:

```
git clone https://github.com/SuperUsersDK/SU-622-SU-kursist.git
```

### Tre steder at køre Claude Code (gennemgået 2026-12-10)

| | Terminal (CLI) | VS Code-udvidelsen | Desktop-appen |
|---|---|---|---|
| Installér | kommandoerne ovenfor | Extensions → "Claude Code" (Anthropic), VS Code 1.94+ | Windows: claude.ai/claude-code/desktop-download?platform=win – derefter fanen **Code** |
| Start | `claude` i projektmappen | Spark-ikonet (Claude-logoet) øverst til højre i editoren | Code → vælg mappen (Local) |
| Skift arbejdsform | Shift+Tab | klik på modens navn nederst i prompten | rækken under prompten |
| Kun her | alle kommandoer, `!kommando`, `claude -p` | markering som kontekst (Alt+K), diff med Accept/Reject | flere sessioner side om side, worktrees |

Alle tre bruger samme login, `settings.json`, `CLAUDE.md`, permissions og skills. Udvidelsen har sin egen kopi af
Claude Code og lægger ikke `claude` på PATH – installér CLI'en også.

| I sessionen | Hvad det gør |
|---|---|
| `/status` | konto, login-metode, model og version |
| `/login` | log ind igen (single sign-on i browseren) |
| `/logout` | log ud – gør det, når kurset er slut |
| `/help` | kommandoer |
| `/model` | vælg model |
| `/exit` | afslut |

| I prompten | Hvad det gør |
|---|---|
| `@fil` | henvis til en fil – Tab fuldfører stien |
| `!kommando` | kør i shell, output til agenten (Windows: Git Bash → bash-syntaks) |
| Esc | afbryd agenten, mens den arbejder |
| Esc Esc | spol tilbage til et tidligere punkt (på tom prompt) |
| Ctrl+V (Windows: Alt+V) | indsæt et skærmbillede |
| Ctrl+T | vis agentens opgaveliste |
| Ctrl+O | transcript-visningen: se værktøjskald og deres output |

## Arbejdsformer og permissions

- **Shift+Tab** skifter mellem manual → accept edits → plan → auto.
- `claude --permission-mode default` starter i manual mode (`manual` er det navn, `claude --help` viser – de er ens); `claude --permission-mode plan` i plan mode.
- `/plan <opgave>` går i plan mode med en opgave.
- Navnene i settings og `--permission-mode`: `default` (manual), `acceptEdits` (accept edits), `plan`, `auto`, `dontAsk` (kun det, allow-reglerne tillader – til CI) og `bypassPermissions` (kun i isolerede containere).

`.claude/settings.json` – reglerne vurderes deny → ask → allow:

```json
{
  "permissions": {
    "allow": ["Bash(python -m pytest *)", "PowerShell(python -m pytest *)"],
    "ask":   ["Bash(git push *)", "PowerShell(git push *)"],
    "deny":  ["Read(./.env)"]
  }
}
```

På Windows kører Claude Code ofte kommandoer i PowerShell, som har sine egne regler (`PowerShell(...)`) – skriv derfor
hver regel for begge. En `Bash(...)`-deny-regel slår PowerShell-værktøjet fra, medmindre der også står en
`PowerShell(...)`-regel i settings. Husk: regler matcher det, Claude Code kan *se* i en kommando.
Rigtige secrets skal ligge, hvor agenten ikke kan nå dem. Sandboxen (`"sandbox": {"enabled": true}`) virker på
macOS, Linux og WSL2 – ikke på native Windows.
Tjek JSON'en efter hver ændring: `python -m json.tool .claude/settings.json` – en syntaksfejl (også en `//`-kommentar)
gør, at filen ikke indlæses, og Claude Code viser en "Settings Error" ved start.

## Kontekst og instruktioner

| Kommando | Brug den når |
|---|---|
| `/init` | du vil have et første udkast til `CLAUDE.md` |
| `/memory` | du vil se og åbne instruktionsfilerne |
| `/context all` | du vil se, hvad der fylder – og om din `CLAUDE.md` er indlæst |
| `/compact <fokus>` | samme opgave, lang historik |
| `/clear` | ny opgave – én opgave, én session |
| `/resume` · `claude --continue` | du vil tilbage til en tidligere session |

`CLAUDE.md` kan importere andre filer: `@AGENTS.md`, `@docs/arkitektur.md`.
Skriv det, agenten ikke kan gætte: kommandoer, regler, hvad der ikke må røres.

## Hvor ligger hvad? `.claude`-mappen

*Dette afsnit er verificeret mod code.claude.com/docs (claude-directory, settings, memory, mcp, skills, sub-agents)
2026-11-14, Claude Code 2.1.325.*

Opsætningen findes på tre niveauer, og de samme slags filer går igen på hvert niveau:

| Niveau | Hvor | Gælder for | I Git? |
|---|---|---|---|
| **Dig** | `~/.claude/` | dig, i alle projekter | nej |
| **Teamet** | `<projekt>/` og `<projekt>/.claude/` | alle, der arbejder i projektet | ja |
| **Dig i dette projekt** | `*.local.*`-filerne i projektet | kun dig, kun her | nej |

Over dem ligger organisationens **managed**-filer, som IT kan rulle ud, og som ingen kan overstyre (se nedenfor).
På Windows er `~` din brugermappe: `~/.claude/` er `%USERPROFILE%\.claude` (PowerShell: `$HOME\.claude`).

### Din opsætning – gælder i alle projekter

```
~/.claude/                      # DIG – aldrig i Git
├── CLAUDE.md                   # dine instruktioner, indlæses i hver session
│                               #   fx "svar på dansk", "jeg bruger pwsh"
├── settings.json               # dine permissions, hooks, env, model ...
├── keybindings.json            # egne tastaturgenveje
├── rules/*.md                  # dine regler – indlæses før projektets
├── skills/<navn>/SKILL.md      # dine skills: /navn, eller agenten vælger
│                               #   dem selv ud fra description
├── agents/<navn>.md            # dine subagents
├── output-styles/*.md          # egne output styles
├── plugins/                    # installerede plugins – styres med /plugin
└── projects/<projektets-sti>/  # én mappe pr. projekt, navngivet efter
    │                           #   stien: / bliver til -
    ├── <session-id>.jsonl      # hele samtalen; slettes efter 30 dage
    └── memory/                 # auto memory – Claudes egne noter
        ├── MEMORY.md           #   første 200 linjer / 25 KB indlæses
        └── <emne>.md           #   læses først, når de er relevante

~/.claude.json                  # en FIL ved siden af mappen – ikke i den.
                                #   Bl.a. MCP-servere med scope user og local
```

### Projektet – teamets opsætning

```
<projekt>/                      # TEAMET – committes og deles via Git
├── CLAUDE.md                   # projektets instruktioner
│                               #   (må også ligge som .claude/CLAUDE.md)
├── CLAUDE.local.md             # kun dig, kun her – læg den i .gitignore
├── AGENTS.md                   # læses kun, hvis der IKKE er en CLAUDE.md.
│                               #   Har I begge: skriv @AGENTS.md i CLAUDE.md
├── .mcp.json                   # teamets MCP-servere – i RODEN,
│                               #   ikke i .claude/
├── src/
│   └── CLAUDE.md               # undermappe: indlæses først, når agenten
│                               #   læser eller retter filer i src/
└── .claude/
    ├── settings.json           # teamets permissions og hooks
    ├── settings.local.json     # kun dig – dine egne allow-regler o.l.
    ├── rules/                  # instruktioner delt op i flere filer
    │   ├── test.md             #   uden paths: indlæses ved start
    │   └── frontend/react.md   #   med paths: i frontmatter: indlæses,
    │                           #   når en matchende fil røres
    ├── skills/<navn>/SKILL.md  # teamets skills
    ├── agents/<navn>.md        # teamets subagents
    ├── commands/*.md           # gammelt format – lav nye som skills
    └── hooks/                  # IKKE en fast mappe: hooks står i
                                #   settings.json. Scriptet, de kalder,
                                #   kan ligge her (som i E09)
```

### Organisationen – managed

| | Windows | macOS | Linux / WSL |
|---|---|---|---|
| Settings | `C:\Program Files\ClaudeCode\managed-settings.json` | `/Library/Application Support/ClaudeCode/managed-settings.json` | `/etc/claude-code/managed-settings.json` |
| Instruktioner | `C:\Program Files\ClaudeCode\CLAUDE.md` | `/Library/Application Support/ClaudeCode/CLAUDE.md` | `/etc/claude-code/CLAUDE.md` |

Samme mappe kan også indeholde `managed-mcp.json` (organisationens MCP-servere). På Windows kan IT også lægge
settings i registreringsdatabasen (`HKLM\SOFTWARE\Policies\ClaudeCode`, via Group Policy eller Intune) – den vinder over
filen. Med Team eller Enterprise kan en administrator også sætte dem på claude.ai: Organization settings → Claude Code
→ Managed settings.

Nøgler, kun organisationen kan låse (eksempler): `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`,
`allowManagedMcpServersOnly` (med `allowedMcpServers`/`deniedMcpServers`), `permissions.disableBypassPermissionsMode`
(`"disable"`), `forceLoginMethod` og `forceLoginOrgUUID`.

### Hvem vinder?

**Settings – det højeste niveau vinder:**

1. Managed (IT) – kan ikke overstyres
2. Kommandolinjen (`claude --settings ...`)
3. `.claude/settings.local.json`
4. `.claude/settings.json`
5. `~/.claude/settings.json`

Står samme nøgle flere steder, vinder det højeste niveau. Lister som `permissions.allow` lægges **sammen**.
Permissions vurderes deny → ask → allow, og en **deny på ét niveau kan ikke åbnes af en allow på et andet** –
hverken fra projektet eller fra dig.

**CLAUDE.md – alt lægges sammen:**

Intet overskrives. Filerne sættes efter hinanden i context window'et, bredest først:
managed → `~/.claude/CLAUDE.md` (og `~/.claude/rules/`) → overmapper → projektets `CLAUDE.md` (og `.claude/rules/`).
Hver mappes `CLAUDE.local.md` kommer lige efter samme mappes `CLAUDE.md`. Undermapper kommer til, når agenten arbejder i dem.
Siger to filer noget forskelligt, er der ingen fast regel for, hvad Claude følger – **undgå modstrid** i stedet for at
regne med rækkefølgen.

**Skills og subagents med samme navn:** for skills vinder din personlige over projektets. For subagents er det
omvendt: projektets vinder over din personlige.

**MCP-servere har tre scopes:** `local` (kun dig, dette projekt) og `user` (dig, alle projekter) gemmes i
`~/.claude.json`. `project` (hele teamet) gemmes i `.mcp.json` i projektroden. Første gang en server fra `.mcp.json`
skal bruges, spørger Claude Code, om du stoler på den.

### settings.local.json og Git

Når Claude Code selv opretter `.claude/settings.local.json`, lægger den
`**/.claude/settings.local.json` i dine **globale** git excludes. Opretter du filen i hånden, skal du selv
gitignore den. Tjek med:

```
git check-ignore -v .claude/settings.local.json   # intet output = filen er IKKE ignoreret
```

### Hvad er indlæst lige nu?

| Kommando | Viser |
|---|---|
| `/status` | linjen *Setting sources*: hvilke settings-filer der er indlæst, og om managed settings gælder |
| `/memory` | instruktionsfilerne (`CLAUDE.md`, `CLAUDE.local.md`, auto memory) – og åbner dem |
| `/context` | hvad der fylder i context window'et: instruktioner, skills, MCP-værktøjer |
| `/permissions` | de allow-, ask- og deny-regler, der gælder |
| `/hooks` · `/mcp` · `/skills` | indlæste hooks, MCP-servere og skills |
| `/reload-skills` | indlæs skills igen – fx en ny `.claude/skills/`-mappe midt i en session |
| Ctrl+O | transcript-visningen: se præcis, hvad et værktøj (fx en MCP-server) returnerede |
| `claude --safe-mode` | start uden CLAUDE.md, skills, hooks og MCP – til at finde ud af, hvad der driller |

## Model og forbrug

```
/model sonnet       # skift model – gemmes som standard for nye sessioner
/model opusplan     # Opus planlægger, Sonnet udfører
/effort low         # mindre tænkning
/usage              # forbrug og grænser
```

Det, der driver forbruget: kontekstens størrelse, tænkning, model, subagents og store værktøjssvar.

## Fra krav til kode og debugging

- Lad agenten læse koden og stille spørgsmål, **før** den skriver kode.
- Plan mode før større ændringer.
- Ét skridt = tre ja'er: det kan tjekkes med én kommando, du kan forklare hele diffen (tommelfinger: under ca. 200
  linjer), og det kan committes alene med grønne tests. Nyt slags tjek → nyt skridt. Skriv "og stop" i prompten.
- **Ctrl+G** åbner agentens plan i din editor, så du kan rette den, før du godkender.
- `!kommando` kører en kommando direkte og lægger outputtet i samtalen (på Windows i Git Bash) – fx `!python -m pytest`.
- Kører agenten i ring (samme fejl tredje gang): Esc → rul tilbage → `/clear` → skarpere prompt.
- Debugging: reproducér med en fejlende test først, bed om hypoteser, ret til sidst.

## Fortryd

```
Esc Esc  eller  /rewind       # tilbage til et checkpoint (kode og/eller samtale)
git status                     # hvad er ændret?
git diff --stat                # hvor meget?
git stash                      # læg det væk
git restore .                  # kassér ændringer i sporede filer
git clean -n                   # vis nye filer (tør-kørsel først)
```

Checkpoints dækker agentens filredigeringer – ikke filer, som kun shell-kommandoer har ændret. Git er dit sikkerhedsnet.

**Spring ind i en øvelse** fra projektets udgangspunkt (tagget `start` fra E01):

```
git stash -u                 # læg dine ændringer væk – også nye filer
git switch -c e08 start      # ny branch fra udgangspunktet (eNN = øvelsen)
git switch -                 # tilbage til den branch, du kom fra
git stash pop                # hent dine ændringer igen
```

Kør kun `git stash pop`, hvis `git stash -u` gemte noget. Svarede den "No local changes to save", henter `pop` en ældre stash.

## Skills, MCP og subagents

```
.claude/skills/<navn>/SKILL.md     # skill: frontmatter med description (name er valgfri – ellers mappenavnet), så en fremgangsmåde
.claude/agents/<navn>.md           # subagent: name, description, tools, model
```

En skill kaldes med `/<navn>` – fx `/ny-regel` fra E06 eller `/release-notes` fra M4.

```markdown
---
name: reviewer
description: Reviews the current diff for bugs. Never edits files.
tools: Read, Grep, Glob, Bash
model: sonnet          # sonnet, opus, haiku, fable, inherit eller et model-id; uden: hovedsessionens model
---
Run git diff. Report file, line, what and why.
```

En subagent har sit eget context window: research på en billigere model, review med friske øjne. Hver subagent koster tokens oveni.

```
claude mcp add <navn> -- <kommando>   # tilslut en lokal MCP-server
claude mcp list                        # hvad er tilsluttet
claude mcp remove <navn>
/mcp                                   # status og værktøjer i sessionen
```

En MCP-server er et værktøj for agenten i sessionen – ikke en afhængighed for dit program.
Læs en MCP-server, et plugin eller et hook, før du installerer det: tool-output kan indeholde instruktioner.

## Hooks

Hooks står i `.claude/settings.json` under `"hooks"`, grupperet efter hændelse (fx `PreToolUse` og `PostToolUse`). Slå
formatet op på code.claude.com/docs/en/hooks. Når du har lavet E09, står den færdige konfiguration nederst under
»Efter øvelserne«.

| Exit-kode | Hvad sker der |
|---|---|
| `0` | intet vises for agenten |
| `2` | stderr vises for agenten |
| alt andet | kun en kort notits til dig |

`/hooks` viser, hvilke hooks der er indlæst. Vises dit hook ikke: `python -m json.tool .claude/settings.json`.

## Review

```
/code-review              # branchen + ucommittede ændringer
/code-review HEAD~1..HEAD # kun den seneste commit
/code-review high 1234    # en pull request
/security-review          # sikkerhed i branchens ændringer
```

Grønne tests er ikke nok: læs diffen, prøv grænsetilfælde, og spørg om testen faktisk beviser noget.

## Når noget ikke indlæses

| Symptom | Tjek |
|---|---|
| `CLAUDE.md` bliver ignoreret | `/context all` – står filen under Memory files? |
| `AGENTS.md` indlæses ikke | Findes der også en `CLAUDE.md`? Så skal den importere `@AGENTS.md` |
| MCP-server eller hook virker ikke | `/mcp`, `/hooks`, `claude --debug` |
| `.mcp.json` bliver ignoreret | Ligger den i projektroden – og ikke i `.claude/`? |
| En setting virker ikke | `/status` → *Setting sources*: er filen indlæst? Overstyres den af et højere niveau? |
| Noget helt andet | `/doctor` – eller `claude --safe-mode` uden udvidelser |

## Tre ting at tage med

1. **Kontekst og krav:** agenten ved kun det, den får. Plan før kode. Små, verificerbare skridt.
2. **Feedback-loops:** tests, Git og hooks. Review AI-kode skarpt.
3. **Sikker brug:** permissions bevidst, secrets i lag – og ansvaret for koden er stadig dit.

## Efter øvelserne

Læs først dette afsnit, når du har lavet E09 og E11 – det er facit til de to øvelsers pointer.

**E09 – hooket, der kører testene** (`.claude/settings.json`):

```json
{ "hooks": { "PostToolUse": [{
    "matcher": "Edit|Write",
    "hooks": [{ "type": "command",
                "command": "python \"${CLAUDE_PROJECT_DIR}/.claude/hooks/run_tests.py\"" }]
}]}}
```

**E11 – hvad en deny-regel ikke kan se:** en regel på `Read(./.env)` stopper Read-værktøjet og genkendte filkommandoer som
`cat`, men ikke et script, der selv åbner filen (fx `python -c "print(open('.env').read())"`). Regler matcher det, Claude Code
kan *se* i en kommando. Derfor: rigtige secrets skal ligge, hvor agenten ikke kan nå dem.
