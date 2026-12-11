# E03 – Fra krav til plan til kode

**Modul:** M3 · **Niveau:** 1 af 2 · **Tid:** 45 min · **Forudsætninger:** E01, E02 (en `CLAUDE.md` i projektet)

## Formål
Du øver dig i at få agenten til at analysere og planlægge, før den koder, at reviewe og rette planen, og at afgøre, hvor store skridt agenten skal tage, før den bygger.

## Kravet
Produktejeren har sendt dette:

> **Find ledigt lokale**
> Som medarbejder vil jeg kunne finde et ledigt lokale til et møde, så jeg ikke skal gennemgå alle bookinger selv.
> Jeg angiver dato, start- og sluttid og antal deltagere. Nogle gange skal vi også bruge skærm eller video.
> Systemet skal vise de lokaler, der passer, med det bedste bud først.
> Vi vil bruge det sådan: `python -m lokalebooking find --date 2026-12-09 --start 08:30 --end 09:30 --attendees 8 --equipment screen`

Kravet er bevidst ikke helt præcist – men kommandoen ligger fast, så tjekket til sidst kan afprøve den.

**Spring ind:** mangler du `CLAUDE.md` fra E02, så fortsæt alligevel – men hold øje med, om agenten genbruger de gamle regler i `legacy/` (det er den slags, en god `CLAUDE.md` forhindrer).

## Opgave
1. Start Claude Code i **plan mode**: `claude --permission-mode plan` (eller tryk Shift+Tab i en kørende session, til statuslinjen viser plan mode). Plan mode er bevidst her: agenten må undersøge, men ikke ændre filer, før du har godkendt planen. Giv agenten kravet. Bed den om at **stille afklarende spørgsmål**, før den laver en plan, fx:
   *"Her er et krav. Analysér kodebasen, og stil mig de spørgsmål du har brug for svar på, før du foreslår en plan."*
2. Svar på spørgsmålene. Tag selv stilling til mindst:
   - Hvad betyder "bedste bud"? (Forslag: mindste lokale, der er stort nok.)
   - Hvad sker der, hvis intet lokale passer?
   - Gælder bookingreglerne (hverdage 07–18) også for søgningen?

   Et svar kunne fx være: *"Bedste bud er det mindste lokale, der er stort nok. Passer intet lokale, så skriv det tydeligt. Ja, reglerne om hverdage 07–18 gælder også for søgningen."* Svar med dine egne beslutninger – det her er bare et eksempel.
3. Bed om planen, fx *"Lav planen nu."* **Læs den kritisk**, før du godkender. Ret den mindst én gang, fx: kræv tests for kanttilfældene, genbrug reglerne fra `create_booking` i stedet for at kopiere dem, eller fjern noget du ikke har bedt om. Du kan vælge "Tell Claude what to change" (i nogle versioner "No, keep planning") og skrive dine rettelser, eller trykke **Ctrl+G** for at redigere planen i din editor. En rettelse kunne lyde: *"Genbrug reglerne fra `create_booking` i stedet for at kopiere dem, og tilføj tests for en lørdag, et tidspunkt uden for åbningstiden og en søgning uden ledige lokaler."* Skriv det, du selv vil have ændret i netop din plan.
4. **Hvor store skridt?** Hold planen op mod reglen fra oplægget: et skridt kan tjekkes med én kommando, giver en diff, du kan forklare (tommelfinger: under ca. 200 linjer), og kan committes alene. Kan du svare ja til alle tre for hele featuren, så er den ét skridt. Ellers bed agenten om at dele planen op, fx *"Del planen i skridt, der hver kan tjekkes med `python -m pytest` og committes alene. Lav skridt 1, commit når testene er grønne, og stop."* Skriv én linje om dit valg.
5. Godkend planen med **"Yes, manually approve edits"**, og lad agenten bygge – logik, `find`-kommando og tests. Vil du ikke godkende hver redigering, så skift til accept edits med **Shift+Tab**: en god plan og tests er rammen. (Vælg ikke "Yes, and use auto mode" – så ser du ingen godkendelser.) Læs diffen og commit efter hvert grønt skridt. Kommer du ikke længere end planen eller skridt 1, er det også et godt resultat – commit det, du har.
6. Afprøv selv: hvilke lokaler er ledige onsdag d. 9. december 2026 kl. 08:30–09:30 til 8 personer med skærm? Kør kommandoen fra kravet, og sammenlign med `python -m lokalebooking bookings --date 2026-12-09`. Stemmer svaret?

## Når du er færdig
- **Kør tjekket – det siger ja eller nej, uanset hvordan du promptede.** Fra projektmappen:
  ```
  python "C:\Kursus\SU-622\exercises\E03-fra-krav-til-kode\tjek\tjek_e03.py"
  # macOS/Linux: python <kursusmappe>/exercises/E03-fra-krav-til-kode/tjek/tjek_e03.py
  ```
  Det kører din `find`-kommando på sine egne testdata (dine data røres ikke) og tjekker, at de rigtige lokaler kommer med – uanset hvordan du har valgt at vise dem. Linjerne under "Husk" er gode spørgsmål, ikke bestå/ikke bestå.
- Den nye logik har tests, og `python -m pytest` er grøn.
- Du har rettet agentens plan mindst én gang, før du godkendte den.
- Du har tjekket svaret i punkt 6 mod bookinglisten.
- Du kan begrunde med de tre ja'er, hvorfor du valgte ét skridt eller flere.
- Arbejdet er committet – mindst én commit pr. grønt skridt.

## Hvis du har ekstra tid
- Kig grundigt på, hvordan "ledig" afgøres. Er du sikker på, at den eksisterende konfliktlogik er korrekt? Skriv en test, der viser det – selv eller fx med *"Hvordan afgør koden, om et lokale er ledigt? Skriv tests for de forskellige måder, en ny booking kan ligge i forhold til en eksisterende."*
- Bed agenten om at skrive en kort beskrivelse af ændringen, som du kunne bruge i en pull request, fx *"Skriv en kort pull request-beskrivelse af `find`-kommandoen: hvad den gør, hvordan den er testet, og hvad den ikke dækker."*
