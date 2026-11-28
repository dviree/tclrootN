---
description: Scopa ny systemarkitektur och skriv resultatet till BACKLOG.md
---

Du ska **scopa** (inte bygga) en ny bit systemarkitektur för detta repo.

Uppgift / område: $ARGUMENTS

Gör så här:

1. Läs `CLAUDE.md` och `SNAPSHOT.md` först för att förstå nuläget. Skanna inte
   hela repot i onödan.
2. Ta fram en genomtänkt plan:
   - Mål och avgränsning.
   - Berörda filer/moduler och hur de hänger ihop med befintlig arkitektur.
   - Konkreta, ordnade arbetssteg (små nog att en billigare modell kan utföra dem).
   - Risker, öppna frågor och testbarhet (kom ihåg: kärnlogik ska vara hårdvarufri).
3. Diskutera avvägningar kort med användaren om något är oklart.
4. **Skriv planen till `BACKLOG.md`**:
   - Lägg stegen under "Att göra" som kryssrutor.
   - Uppdatera `>RESUME HERE` så nästa session kan börja direkt.
5. Bygg inget nu om användaren inte uttryckligen ber om det — syftet är att lämna
   över en körbar plan.

Tips: kör gärna detta med en kraftfull modell (t.ex. Fable) och låt sedan en
billigare modell utföra arbetet från BACKLOG.
