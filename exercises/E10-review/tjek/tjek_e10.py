"""E10 check: does your REVIEW.md hold a usable review? Independent of how you prompted the agent.

Run from your project folder (the one with REVIEW.md), any branch:

    python "<kursusmappe>\\exercises\\E10-review\\tjek\\tjek_e10.py"

It reads REVIEW.md and changes nothing. Part 1 checks the form the exercise asks for: 2-4 comments under
"Kommentarer", each with a file name and a line. Part 2 is a checklist: it looks for words that show you found the
problems in the pull request. That is a rough measure - a script can't judge a review - so if you found something and
the check doesn't see it, show your instructor. Exit code 0 means the form is right and at least three problems are
described.
"""

import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

REVIEW = Path.cwd() / "REVIEW.md"
FILES = r"(?:booking|cli|test_weekly)\.py"
LINE = r"(?:linje|linjerne|line|lines|l\.)\s*\d+|\.py\s*[:#(]\s*L?\d+|#L\d+"

# What the planted problems look like in a review, in Danish or English. Named after the README's hints, so a
# participant who runs the check early gets a pointer, not the answer.
PLANTED = [
    ("antal og datoer: får du de uger, du bad om?", [
        r"range\(\s*1\s*,", r"range\(\s*weeks\s*\)", r"off[- ]?by[- ]?one", r"weeks\s*-\s*1",
        r"(første|start)[- ]?(uge|ugen|dato|datoen|booking|bookingen)", r"\b3\s+(bookinger\s+)?(i stedet for|frem for)\s+4",
        r"\b(fik|får|giver|laver|kun)\s+(kun\s+)?(3|tre)\b", r"(first|initial|starting)\s+(week|date|occurrence)",
        r"one\s+(booking\s+)?too\s+few", r"(é|e)n\s+(booking\s+|uge\s+)?for\s+(lidt|få)"]),
    ("en uge, der er optaget: får brugeren besked?", [
        r"except\s+bookingerror", r"\bslug", r"swallow", r"lydløs", r"silent", r"skjul", r"\bcontinue\b",
        r"uden\s+(\w+\s+)?(besked|fejl|advarsel|at\s+sige|at\s+melde)", r"ingen\s+(besked|fejlbesked|advarsel)",
        r"ukendt\s+lokale", r"unknown\s+room", r"--room\s+small", r"forsvinder", r"ignorer"]),
    ("testen: beviser den noget?", [
        r"assert\s+created", r"ikke[- ]tom", r"non[- ]?empty", r"not\s+empty", r"truthy", r"len\(\s*created",
        r"beviser\s+(ingenting|intet|ikke|kun|næsten)", r"proves?\s+(nothing|little)", r"værdiløs", r"meningsløs",
        r"(tjekker|tester|asserter|checker|checks|tests)\s+(kun|ikke|bare|only)", r"svag(e)?\s+test"]),
]
EXTRA = [
    ("book-weekly bruger ikke local_datetime (tidszoner)", [
        r"local_datetime", r"tidszone", r"time\s?zone", r"tzinfo", r"offset-?(naive|aware)", r"fromisoformat"]),
    ("--weeks 0 eller negativ giver ingen fejl", [
        r"--weeks\s+-?0", r"weeks\s*(<=?|==|=)\s*0", r"negativ", r"\b(0|nul)\s+uger", r"validering\s+af\s+(--)?weeks"]),
]

failed = 0


def report(ok: bool, text: str, hint: str = "") -> None:
    global failed
    failed += not ok
    print(f"  {'OK  ' if ok else 'FEJL'} {text}" + ("" if ok or not hint else f"\n       {hint}"))


def section(lines: list[str], title: str) -> list[str] | None:
    """The lines under a heading such as '## Kommentarer', up to the next heading at the same level or higher."""
    for i, line in enumerate(lines):
        if m := re.match(rf"(#+)\s*{title}\b", line.strip(), re.IGNORECASE):
            level = len(m.group(1))
            body = []
            for line in lines[i + 1:]:
                h = re.match(r"(#+)\s", line.strip())
                if h and len(h.group(1)) <= level:
                    break
                body.append(line)
            return body
    return None


def comments(body: list[str]) -> list[str]:
    """Split the Kommentarer section into comments: by sub-heading, else by top-level list item, else by paragraph."""
    if any(re.match(r"#+\s", line.strip()) for line in body):
        starts = r"\s*#+\s"
    elif any(re.match(r"\s?([-*+]|\d+[.)])\s", line) for line in body):
        starts = r"\s?([-*+]|\d+[.)])\s"
    else:
        return [p for p in re.split(r"\n\s*\n", "\n".join(body)) if p.strip()]
    found: list[str] = []
    for line in body:
        if re.match(starts, line):
            found.append(line)
        elif found:
            found[-1] += "\n" + line
    return [c for c in found if c.strip()]


if not REVIEW.is_file():
    print("E10 - review af pull requesten\n")
    report(False, "REVIEW.md findes i projektmappen",
           "Opret den i punkt 3 (i projektmappen, fx $HOME\\lokalebooking). Kør tjekket fra samme mappe.")
    print("\n1 punkt(er) mangler.")
    sys.exit(1)

text = REVIEW.read_text(encoding="utf-8", errors="replace")
lines = text.splitlines()

print("Del 1 - formen\n")
body = section(lines, "Kommentarer")
report(body is not None, "REVIEW.md har en overskrift \"Kommentarer\"", "Skriv kommentarerne under den (punkt 6).")
found = comments(body or [])
placed = [c for c in found if re.search(FILES, c, re.IGNORECASE) and re.search(LINE, c, re.IGNORECASE)]
report(len(placed) >= 2, f"mindst 2 kommentarer med filnavn og linje ({len(placed)} af {len(found)})",
       "Hver kommentar: filnavn og linje (fx booking.py, linje 126), hvad er galt, hvorfor, og hvad bør ske.")

print("\nDel 2 - afkrydsningsliste over problemerne\n")
planted = 0
for title, patterns in PLANTED:
    hit = any(re.search(p, text, re.IGNORECASE) for p in patterns)
    planted += hit
    print(f"  {'OK  ' if hit else '--  '} {title}")
extras = [title for title, patterns in EXTRA if any(re.search(p, text, re.IGNORECASE) for p in patterns)]
for title in extras:
    print(f"  OK   ekstra fund: {title}")
total = planted + len(extras)
print()
report(total >= 3, f"du har beskrevet mindst tre problemer ({planted} af de 3 plantede"
       + (f" + {len(extras)} ekstra" if extras else "") + ")",
       "Se hints i README'en. Har du beskrevet et problem, som tjekket ikke ser, så vis det til instruktøren.")

print("\nHusk:")
print(f"  {'OK  ' if section(lines, 'Noter') is not None else 'HUSK'} en overskrift \"Noter\" med, hvad funktionen lover,"
      " og hvad du ville afprøve (punkt 3)")
print(f"  {'OK  ' if len(found) <= 4 else 'HUSK'} 2-4 kommentarer" + ("" if len(found) <= 4 else
      f" - du har {len(found)}. Hvilke ville du skrive på en rigtig PR?"))
print(f"  {'OK  ' if re.search(r'hvorfor|fordi|why|because|derfor', text, re.IGNORECASE) else 'HUSK'}"
      " kommentarerne siger hvorfor, ikke bare 'ret det'")

print()
print("Alt er på plads: reviewet har form og indhold." if not failed else f"{failed} punkt(er) mangler.")
sys.exit(1 if failed else 0)
