# MI használat

Röviden: használtam MI-t, de a lényegi döntéseket (súlyok, duális/jelenlét, stressz) magam állítottam össze / javítottam.

## Eszközök
- ChatGPT – főleg képletekhez és “hogyan kéne összerakni” tippekhez
- Copilot – VS Code-ban kódkiegészítés
- Claude – néha átnézésre, magyarázatokhoz

## Mire ment el idő
Az elején túl sokat bíztam a ChatGPT súlyaira. Az első generált átlagnál a jelenlét majdnem mindent vitt, ami nálam nem stimmelt (nem duálisnál nem kötelező az előadás). Ezt átírtam.

A stressznél is elcseszte: a sok tanulást büntette. Én meg pont azt akartam, hogy a tanulás önmagában ne legyen “rossz”.

## Hol baszódott el konkrétan
- ChatGPT: jelenlét-súly túl nagy → átírva (duális: 0.22, nem duális: ~0.025)
- ChatGPT: stressz ≈ tanulási órák → kidobva, terhelés alapú lett
- Copilot: angol chart title-ök → magyarra cseréltem
- Claude: klaszterhez olyan feature-t is bedobott ami a célból jön → nem használtam
- “minden futáskor új random CSV” tipp → nem. Maradt 7 előre generált fájl, különben nem lehet összehasonlítani

## Mit néztem át magam
- generate_data.py súlyok
- stress.py
- munka / duális ágak
- a felület szövegei (hogy ne legyen gépies)

Ha valami furcsa az eredményben: először az adathalmazt cseréld (adat_1…7), mert seedtől függően ugrál.
