# E04 – Find og ret en fejl

**Modul:** M3 · **Niveau:** 2 af 2 · **Tid:** 25 min · **Forudsætninger:** E01

## Formål
Du styrer selv en disciplineret fejlsøgning med agenten – reproducér, forstå, ret og bevis – ud fra en rigtig fejlrapport. Ingen trin-for-trin-opskrift denne gang: du bruger arbejdsgangen fra M3 og bestemmer selv, hvad du beder agenten om, og hvornår.

## Fejlrapporten
> **Support-sag #4711 – Dobbeltbooking af Kronborg**
> Hej. Onsdag d. 9. december havde Salg booket Kronborg 09:00–11:00 til en kundeworkshop. Da de kom, sad udviklingsteamet derinde – de havde booket 08:30–10:00 og fik ingen fejl. Systemet burde vel sige nej?
> Mvh. Lars, Salg

## Opgave
Find årsagen til sag #4711, og ret den, så du kan **bevise**, at den er rettet.

Du formulerer selv dine prompts. En første prompt kunne være: *"Her er en fejlrapport fra support. Læs den, og fortæl mig, hvordan du vil finde årsagen, før du ændrer noget."* (efterfulgt af sagen). Skriv din egen – det her er bare et eksempel.

Rammer:
- Sørg for, at `git status` er ren – commit dit arbejde fra E03 først. Så viser `git diff` kun, hvad agenten ændrer, og du kan fortryde det med `git restore .` (og `git clean -n` for nye filer).
- Agenten må ikke rette koden, før der findes en test, der fejler af den rigtige grund. Brug gerne manual mode (`claude --permission-mode default`), så du kan afvise en rettelse, der kommer for tidligt.
- Afprøv ikke fejlen ved at booke mod `data/bookings.json` – reproducér den med en test, der bruger `service`-fixturen fra `tests/conftest.py`.
- Sagen nævner ét tilfælde. Overvej selv, hvilke andre måder to tidsintervaller kan overlappe på – og hvilke der skal være tilladt.
- **Stop i tide.** Kører agenten i ring – samme fejl for tredje gang, eller den vil rette testen i stedet for koden – så lad være med at redde sessionen. Tryk Esc, rul tilbage (`/rewind` eller `git restore .`), kør `/clear`, og start forfra med en skarpere prompt, der indeholder det, du har lært. Den kunne fx lyde: *"Sag #4711: Jeg har en test, der fejler, fordi en overlappende booking bliver accepteret. Find årsagen, vis mig linjen, og ret den med den mindst mulige ændring. Ret ikke testene."* – men brug det, du selv har fundet ud af.

**Spring ind:** faldt du fra i E03, eller er fejlen allerede rettet (fx af agenten i E03)? Det gør ikke noget – E04 kræver kun projektet, som det var i E01. Start på en ny gren fra udgangspunktet: `git stash -u` og `git switch -c e04 start`. Bagefter kommer du tilbage med `git switch -` – og `git stash pop`, men kun hvis `git stash -u` gemte noget. Svarede den "No local changes to save", så lad være: så henter `pop` en ældre stash.

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen (`cd $HOME\lokalebooking`):
  ```
  python "C:\Kursus\SU-622\exercises\E04-fejlsoegning\tjek\tjek_e04.py"
  # macOS/Linux: python <kursusmappe>/exercises/E04-fejlsoegning/tjek/tjek_e04.py
  ```
  Du skal se `OK` på alle otte overlap-tilfælde. Tjekket rører ikke dine data. Linjerne under "Husk" er gode vaner, ikke bestå/ikke bestå.
- Der er en regressionstest, som du har set fejle før rettelsen, og som er grøn efter.
- Både "starter før og slutter inden i" og "omslutter helt" er dækket af tests.
- To bookinger, der kun rører hinanden (den ene slutter 10:00, den anden starter 10:00), er stadig tilladt – og det er der også en test for.
- Rettelsen er lille, eksisterende tests er ikke ændret, og `python -m pytest` er grøn.
- Du kan forklare diffen (`git diff`) linje for linje – og hvorfor rettelsen fjerner årsagen, ikke kun symptomet.
- Rettelsen er committet med en besked, der henviser til sagen.
- Du kan sige, hvornår du ville have stoppet og startet forfra – og om du gjorde det.

## Hvis du sidder fast
Tag ét hint ad gangen – prøv selv, før du læser det næste.

1. **Reproducér først.** Giv agenten fejlrapporten og bed om en test – ikke en rettelse:
   *"Her er en fejlrapport. Reproducér fejlen med en test, der fejler. Ret ikke koden endnu."*
2. **Se den fejle selv.** Kør `python -m pytest`. Fejler testen, fordi bookingen bliver *accepteret*? (Fejler den af en anden grund, fx en tastefejl i testen, er den ikke en reproduktion endnu.)
3. **Forstå, før du retter.** Bed om årsagen og evidens: *"Hvad er årsagen? Vis linjen. Er der andre tilfælde, der fejler på samme måde?"* Tegn evt. de fire måder, et nyt interval kan ligge i forhold til et eksisterende: starter før og slutter inden i, omslutter, ligger inden i, starter inden i og slutter efter.
4. **Ret og bevis.** Lad agenten rette med den mindst mulige ændring og køre hele testsuiten: *"Ret fejlen med den mindst mulige ændring. Ændr ikke eksisterende tests, og kør hele testsuiten bagefter."*
5. **Review.** Læs `git diff`, testene først. Dækker de også "omslutter helt" og "rører kun"? Commit med en besked, der nævner #4711.

## Hvis du har ekstra tid
Ny sag:
> **Support-sag #4712** – Vi er præcis 6 personer og ville booke Frederiksborg, som har 6 pladser. Systemet siger "Frederiksborg has room for 6 people" og afviser bookingen?!

Samme disciplin – men denne gang uden hints: test først, så rettelse. Din første prompt kunne være *"Her er support-sag #4712. Reproducér den med en test, der fejler, og ret ikke koden endnu."*
