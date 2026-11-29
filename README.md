# Univerzális 3D objektumelemző rendszer

**Széchenyi István Egyetem – Csoportos Projektlabor 1 (2026. őszi félév)**  
**Projektcsoport:** N02 *(Orbán Márton, Borbély Mihály, Kis Máté, Pandur Olivér, Szabó Gergő)*

Ez a projekt egy Python alapú, teljesen automatizált 3D modell- és pontfelhő-elemző rendszer. A program egy megadott bemeneti mappából beolvas tetszőleges `.stl`, `.obj` és `.ply` fájlokat, elvégzi a tárgyak elkülönítését, mérését és alak-kategorizálását, majd az eredményeket automatikusan egy strukturált Excel-jegyzőkönyvbe (`Jegyzokonyv.xlsx`) exportálja, miközben egy közös, interaktív 3D ablakban megjeleníti őket.

---

## Főbb funkciók

- **Univerzális bemenetkezelés:** Támogatja a `.stl`, `.obj` és `.ply` formátumú 3D modelleket, automatikus mappabeolvasással.
- **Pontfelhő-generálás:** Egyenletes, 10 000 pontos Poisson-mintavételezés modellenként.
- **Skálafüggetlen DBSCAN klaszterezés:** Különböző méretű objektumok automatikus elkülönítése.
- **Forgatásfüggetlen mérés (OBB):** Oriented Bounding Box alapú X, Y, Z kiterjedés-meghatározás, amely elforgatott tárgyaknál is pontos marad.
- **Automatikus alak-kategorizálás:** A méretarányok alapján három kategóriába sorolja az elemeket (*Hosszúkás / Rudas*, *Lapos / Lemezes*, *Kompakt / Tömbszerű*).
- **Jegyzőkönyv-generálás és 3D vizualizáció:** Automatikus adatmentés a `Jegyzokonyv.xlsx` fájlba és közös, forgatható 3D nézet az Open3D segítségével.
- **Teljes hordozhatóság:** Relatív útvonalak használata, így a program külön konfiguráció nélkül bármely gépen reprodukálhatóan futtatható.

---

## Követelmények és telepítés

A futtatáshoz **Python 3.9 – 3.12** verzió ajánlott (az Open3D kompatibilitása miatt).

### 1. Repó letöltése
```bash
git clone [https://github.com/Mhartszi/projektlabor-3d-azonositas.git](https://github.com/Mhartszi/projektlabor-3d-azonositas.git)
cd projektlabor-3d-azonositas
```

### 2. Szükséges könyvtárak telepítése
```bash
pip install open3d numpy openpyxl
```

---

## Futtatás

```bash
python main.py
```

> **Fontos megjegyzések a futtatás előtt:**
> - A helyes működéshez a `Jegyzokonyv.xlsx` kijelölt adattáblájának üresnek kell lennie (ne maradjanak benne korábbi futtatásból származó értékek).
> - A program indítása előtt zárd be a `Jegyzokonyv.xlsx` fájlt az Excelben, különben a szkript nem fogja tudni felülírni.

---

## Mappaszerkezet

- `main.py` – A végleges, univerzális feldolgozó szkript.
- `tesztmodellek/` – A validáláshoz használt 9 db eltérő geometriájú 3D modell.
- `Jegyzokonyv.xlsx` – Az automatikusan generált mérési jegyzőkönyv.
- `prototipusok/` – A korábbi mérföldkövek (Stanford Bunny, Váza) fejlesztési fázisai archiválási céllal.
