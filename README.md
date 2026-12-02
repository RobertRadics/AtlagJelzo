# AtlagJelzo – Tanulmányi eredmények elemzése

Interaktív Python alkalmazás hallgatói teljesítmény elemzéséhez. Mesterséges adatokon vizsgálja, milyen tényezők hatnak a tanulmányi átlagra és a bukásveszélyre, majd böngészőben mutatja az eredményeket és egy diákra adott előrejelzést.

## Bevezetés

A projekt a „Haladó programozás” tárgy beadandója (tanulmányi eredmények elemzése). A cél nem kutatási tanulmány készítése volt, hanem egy működő demó: adatbetöltés, korreláció, regresszió, osztályozás, klaszterezés, ábrák és webes előrejelzés egy helyen.

Az adatok szándékosan szintetikusak. Így nincs adatvédelmi korlát, és ugyanaz a pipeline több mintán is lefuttatható.

## Gyors indítás

### Előfeltételek

- Python 3.10 vagy újabb
- pip csomagkezelő

### Telepítés

```bash
# Függőségek telepítése
pip install -r requirements.txt

# Webes alkalmazás indítása
python app.py

# Vagy csak terminálos elemzés
python main.py

# Gyors ellenőrzés példadiákokkal
python teszt.py
```

A webes felület általában itt nyílik meg: `http://127.0.0.1:5000`  
Kilépés: `Ctrl+C` a terminálban.

## Funkciók

- **Adatelemzés:** korreláció, átlag-előrejelzés (regresszió), bukásveszély (osztályozás), hallgatói csoportok (klaszterezés)
- **Webes felület:** Flask alapú háromnézetes UI (Elemzés, Ábrák, Előrejelzés)
- **Több adathalmaz:** hét előkészített CSV a `data/` mappában
- **Ábrák:** magyar nyelvű magyarázatokkal, témakörökre bontva
- **Előrejelzés:** egy konkrét diákra tippelt átlag, bukásveszély és becsült stressz
- **Munka / duális logika:** a jelenlét és a munka hatása nem ugyanúgy számít a két helyzetben
- **Terminálos futtatás:** `main.py` és `teszt.py` böngésző nélkül is használható

## Projekt struktúra

```text
AtlagJelzo/
├── data/                      # CSV adathalmazok
│   ├── hallgatok_altalanos.csv
│   ├── hallgatok_sok_dolgozo.csv
│   ├── hallgatok_dualis.csv
│   ├── hallgatok_kis_evfolyam.csv
│   ├── hallgatok_05.csv
│   ├── hallgatok_06.csv
│   └── hallgatok_07.csv
├── src/                       # Elemző modulok
│   ├── pipeline.py            # Teljes elemzés összefogása
│   ├── preprocessing.py       # Adatelőkészítés
│   ├── correlation.py         # Összefüggések
│   ├── regression.py          # Átlag tippelése
│   ├── classification.py      # Bukásveszély
│   ├── clustering.py          # Diákcsoportok
│   ├── visualization.py       # Ábrák mentése
│   ├── stress.py              # Stresszbecslés
│   ├── datasets.py            # Adathalmaz-lista
│   └── labels.py              # Magyar feliratok, ábra-katalógus
├── templates/                 # HTML sablon
│   └── index.html
├── static/                    # Webes stílus és JS
│   ├── css/style.css
│   └── js/app.js
├── results/                   # Ábrák, modellek, összefoglaló
│   └── models/                # Mentett regressziós és osztályozó modellek
├── app.py                     # Flask webes alkalmazás
├── main.py                    # Terminálos teljes elemzés
├── teszt.py                   # Gyors próba példadiákokkal
├── requirements.txt           # Python függőségek
├── AI_USAGE.md                # MI-eszközök használata
└── README.md                  # Ez a fájl
```

## Technológiai stack

- **Python:** programozási nyelv
- **NumPy / Pandas:** numerikus számítások és táblázatos adatok
- **scikit-learn:** regresszió, osztályozás, klaszterezés
- **Matplotlib / Seaborn:** ábrák
- **joblib:** modellek mentése és betöltése
- **Flask:** helyi webes felület

## Használat

### Webes felület

1. **Elemzés:** válassz adathalmazt (`adat_1` … `adat_7`), majd indítsd az elemzést.
2. **Ábrák:** témakörönként nézd meg a képeket (átlagok, munka/duális, tippelés, bukásveszély, csoportok).
3. **Előrejelzés:** add meg egy diák adatait, és nézd meg a tippelt átlagot, bukásveszélyt és stresszt.

### Terminál

```bash
python main.py
python teszt.py --adat adat_1
python teszt.py --csak-elorejelzes
```

## Adathalmazok

A `data/` mappában hét CSV található. Ezek mesterséges hallgatói adatok: valódi személyes adatokat szándékosan nem használtam.

Mindegyik fájl tartalmazza többek között:

- szak, évfolyam
- tanulási órák, jelenlét, házi készítés
- munkaóra, duális státusz
- tanulmányi átlag, bukásveszély

Az Elemzés fülön választható, melyik mintán fusson a pipeline.

## Eredmények

Az elemzés után a `results/` mappába kerülnek:

- PNG ábrák (korreláció, modellek, klaszterek, munka/duális)
- mentett modellek (`results/models/`)
- rövid összefoglaló JSON

## MI használat

Az MI-eszközök használatát külön fájl dokumentálja: [AI_USAGE.md](AI_USAGE.md).
