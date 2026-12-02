# MI-eszközök használata

Ez a fájl dokumentálja, milyen mesterségesintelligencia-eszközöket használtam a projekt során, mire, és hol kellett saját döntéssel javítanom a kapott javaslatokat.

## Bevezetés

A fejlesztéshez használtam MI-t, de a lényegi szabályokat (átlagsúlyok, duális/jelenlét logika, stresszszámítás, felület szövegei) magam állítottam össze vagy javítottam. Az MI inkább magyarázatokra és kódkiegészítésre szolgált, nem a program elkészítése.

## Használt eszközök

- **ChatGPT:** képletekhez és a CSV-k generálásának átgondolásához.
- **GitHub Copilot:** VS Code-ban kódkiegészítéshez
- **Claude:** időnként amikor a tesztelés nem működött akkor a hiba keresése a kódban és szintén a CSV-k generálásához.

## Hol segített

- a modulok szétválasztásában (preprocessing, regresszió, osztályozás, vizualizáció)
- a scikit-learn pipeline tipikus mintáiban
- a Flask végpontok és a frontendes státuszkezelés vázában

## Hol kellett javítani

Az elején a képletek vizsgálatánál ChatGPT-t is használtam, hogy jobban átlássam a számítások menetét. A kapott eredmények viszont több helyen nem voltak használhatók, ezért inkább a kiadott anyagokra és a saját logikámra támaszkodtam.

A fájlok legenerálásában mind a Claude és a ChatGPT folyamatosan vétett hibát, még akkor is amikor többszöri módon át vizsgáltam. Viszont mivel valódi hallgatók adatait, nem szerettem volna felhasználni, nehogy sértsem a privát adatok kiadását. Ezért sokszori újra próbálkozás után sikerült a kettő AI segítségével, több CSV fájlt létrehoznom.

A stresszszámítás első változata is félrement: a sok tanulást büntette. Én viszont azt akartam, hogy a tanulás önmagában ne növelje a stresszt; inkább az alváshiány, a munka, a házi lemaradás és duálisnál a gyenge jelenlét számítson.

További javítások:

- jelenlét súlya: duálisnál erősebb, nem duálisnál csak enyhe
- a klaszterezésnél nem kerültek be olyan jellemzők, amelyek a célváltozóból származnak

## Összegzés

Az MI gyorsította a munkát, de a projekt döntései és a végleges szabályok saját ellenőrzésen mentek át. Az egyes eredmények közötti eltérések történése annak folyamán történik, hogy több oldalról tudjuk figyelni, hogy hogyan változnak az adatok, minden egyes csoportok között.
