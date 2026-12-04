# E03 – Fra krav til plan til kode

**Modul:** M3 · **Niveau:** 1 af 2 · **Tid:** 45 min · **Forudsætninger:** E01, E02 (en `CLAUDE.md` i projektet)

## Formål
Du øver dig i at få agenten til at analysere og planlægge, før den koder, at reviewe og rette planen, og at implementere i små, testede skridt.

## Kravet
Produktejeren har sendt dette:

> **Find ledigt lokale**
> Som medarbejder vil jeg kunne finde et ledigt lokale til et møde, så jeg ikke skal gennemgå alle bookinger selv.
> Jeg angiver dato, start- og sluttid og antal deltagere. Nogle gange skal vi også bruge skærm eller video.
> Systemet skal vise de lokaler, der passer, med det bedste bud først.

Kravet er bevidst ikke helt præcist.

## Opgave
1. Start Claude Code i **plan mode**: `claude --permission-mode plan` (eller tryk Shift+Tab i en kørende session, til statuslinjen viser plan mode). Plan mode er bevidst her: agenten må undersøge, men ikke ændre filer, før du har godkendt planen. Giv agenten kravet. Bed den om at **stille afklarende spørgsmål**, før den laver en plan, fx:
   *"Her er et krav. Analysér kodebasen, og stil mig de spørgsmål du har brug for svar på, før du foreslår en plan."*
2. Svar på spørgsmålene. Tag selv stilling til mindst:
   - Hvad betyder "bedste bud"? (Forslag: mindste lokale, der er stort nok.)
   - Hvordan angives udstyr på kommandolinjen?
   - Hvad sker der, hvis intet lokale passer?
3. Bed om planen. **Læs den kritisk**, før du godkender. Ret den mindst én gang, fx: del den i mindre skridt, kræv tests før CLI, eller fjern noget du ikke har bedt om. Du kan vælge "Tell Claude what to change" (i nogle versioner "No, keep planning") og skrive dine rettelser, eller trykke **Ctrl+G** for at redigere planen i din editor. Godkend med "Yes, manually approve edits", så du ser hver ændring.
4. Lad agenten implementere i små skridt:
   1. Logik i `BookingService` + tests
   2. *Valgfrit, hvis tiden rækker:* CLI-kommando (fx `find --date ... --start ... --end ... --attendees ... [--equipment screen]`)

   Kør `python -m pytest` mellem skridtene, og commit når et skridt er grønt. Skridt 1 er nok til at være færdig – planlægningen og reviewet af planen er det vigtigste i øvelsen.
5. Afprøv: hvilke lokaler er ledige onsdag d. 9. december 2026 kl. 08:30–09:30 til 8 personer med skærm? Har du lavet CLI-kommandoen, så brug den. Ellers bed agenten om at kalde den nye metode med de værdier (eller skriv en test). Sammenlign med `python -m lokalebooking bookings --date 2026-12-09`. Stemmer svaret?

## Når du er færdig
- Der er ny logik i `BookingService`, som finder ledige lokaler sorteret efter bedste bud.
- Den nye logik har tests, og `python -m pytest` er grøn.
- Du har rettet agentens plan mindst én gang, før du godkendte den.
- Du har tjekket svaret i punkt 5 mod bookinglisten.
- Arbejdet er committet – mindst én commit pr. grønt skridt.

## Hvis du har ekstra tid
- Kig grundigt på, hvordan "ledig" afgøres. Er du sikker på, at den eksisterende konfliktlogik er korrekt? Skriv en test, der viser det.
- Bed agenten om at skrive en kort beskrivelse af ændringen, som du kunne bruge i en pull request.
