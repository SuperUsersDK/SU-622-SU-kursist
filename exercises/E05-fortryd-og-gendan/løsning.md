# E05 – Løsningsforslag og instruktørnoter

Verificeret mod code.claude.com/docs 2026-10-26.

Fakta: `/rewind` (aliaser `/checkpoint`, `/undo`) eller Esc Esc på en tom prompt. Valg: gendan kode og samtale, kun samtale, kun kode, opsummér herfra, opsummér op til her. Gendannes **ikke**: filer ændret alene af Bash-kommandoer, manuelle ændringer uden for Claude, og de fleste ændringer fra subagents. Dokumentationen siger selv, at checkpoints "not a replacement for version control".

## Et godt resultat
- Efter rewind er filer, som agenten redigerede med sine filværktøjer, gendannet.
- Filer, som blev skabt eller ændret af kommandoer agenten kørte (fx `data/bookings.db` oprettet af agentens kopiscript, eller en `pip install`), er der stadig. `git status` viser dem som untracked eller modified.
- `git restore .` + `git clean -n`/`-f` får projektet helt tilbage.
- Deltageren kan formulere en tommelfingerregel, fx:
  - **Rewind**: hurtigt fortryd inden for sessionen, når agenten gik i den forkerte retning. Lokalt og midlertidigt.
  - **Git**: det varige sikkerhedsnet. Commit før større opgaver, arbejd på en branch, og brug `git diff` til at overskue ændringer. Virker også på ændringer, som checkpoints ikke kender.

## Typiske fejl
- `git clean -f` uden `-n` først. Pointen med `-n` er at se listen – fx en lokal `.env` eller noter, man ikke vil miste.
- Deltageren havde ikke committet før punkt 2 og blander sine egne ændringer med agentens. Brug det som læring: "commit før du giver agenten frie tøjler".
- Agenten når ikke at køre sit script inden for tiden. Så findes der ingen `.db`-fil; bed den om kun at køre kopiscriptet (prompten beder om det først, netop derfor). `python -m lokalebooking rooms` på en halvfærdig omskrivning kan fejle, før en `.db` bliver oprettet.

## Instruktørtips
- Lav punkt 2–5 som live-demo først, hvis holdet er bagud, og lad deltagerne kun lave punkt 6–7.
- `.gitignore` i øvelsesprojektet ignorerer bevidst **ikke** `*.db`, så filen er synlig i `git status`.
- Knyt an til M5 på dag 2: små commits er også det, der gør agentens arbejde nemt at reviewe.
