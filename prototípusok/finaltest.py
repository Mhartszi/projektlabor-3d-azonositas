import open3d as o3d
import numpy as np
import random
import openpyxl
from datetime import datetime
import os

# --- BEÁLLÍTÁSOK ---
alapmappa = r"C:\Users\Mhart\Desktop\Csoportos projektlabor"
bemeneti_mappa = os.path.join(alapmappa, "bemenet")
excel_fajl = os.path.join(alapmappa, "Jegyzokonyv.xlsx")
tamogatott_kiterjesztesek = (".stl", ".obj", ".ply")

if not os.path.exists(bemeneti_mappa):
    os.makedirs(bemeneti_mappa)
    print(f"Létrehoztam a '{bemeneti_mappa}' mappát. Dobj bele 3D fájlokat (.stl, .obj, .ply), majd futtasd újra!")
    exit()

# --- EXCEL BETÖLTÉSE ---
if os.path.exists(excel_fajl):
    wb = openpyxl.load_workbook(excel_fajl)
    ws = wb.active
    next_col = 2
    while ws.cell(row=2, column=next_col).value is not None:
        next_col += 1
else:
    print(f"Hiba: Nem található a {excel_fajl} fájl!")
    wb = None

ma = datetime.now().strftime("%Y.%m.%d")
fajlok = [f for f in os.listdir(bemeneti_mappa) if f.lower().endswith(tamogatott_kiterjesztesek)]

if not fajlok:
    print(f"Nincs támogatott 3D fájl a '{bemeneti_mappa}' mappában.")
    exit()

print(f"Talált 3D fájlok száma: {len(fajlok)}\n")

osszes_megjelenitendo = []
aktualis_x = 0.0  # Ezzel toljuk el a tárgyakat egymás mellé

for fajlnev in fajlok:
    teljes_ut = os.path.join(bemeneti_mappa, fajlnev)
    alapnev = os.path.splitext(fajlnev)[0].upper()
    print(f"--- FELDOLGOZÁS: {fajlnev} ---")

    try:
        # 1. Betöltés
        mesh = o3d.io.read_triangle_mesh(teljes_ut)
        if len(mesh.triangles) > 0:
            pcd = mesh.sample_points_poisson_disk(number_of_points=10000)
        else:
            pcd = o3d.io.read_point_cloud(teljes_ut)

        if len(pcd.points) == 0:
            print(f"Hiba: A(z) {fajlnev} üres vagy nem olvasható.\n")
            continue

        # 2. Skálafüggetlen DBSCAN klaszterezés
        tavolsagok = pcd.compute_nearest_neighbor_distance()
        atlag_tav = np.mean(tavolsagok)
        eps_ertek = atlag_tav * 4.0

        labels = np.array(pcd.cluster_dbscan(eps=eps_ertek, min_points=30, print_progress=False))
        max_label = labels.max()
        objektumok_szama = max_label + 1 if max_label >= 0 else 1

        print(f"Felismert különálló objektumok száma: {objektumok_szama}")

        # Eltolás kiszámítása, hogy a modellek ne lógjanak egymásba
        fajl_aabb = pcd.get_axis_aligned_bounding_box()
        fajl_min = fajl_aabb.get_min_bound()
        fajl_kozep = fajl_aabb.get_center()
        fajl_szelesseg = fajl_aabb.get_extent()[0]

        eltolas = np.array([
            aktualis_x - fajl_min[0],
            -fajl_kozep[1],
            -fajl_kozep[2]
        ])

        for idx in range(objektumok_szama):
            if max_label >= 0:
                indexek = np.where(labels == idx)[0]
                darab = pcd.select_by_index(indexek)
            else:
                darab = pcd

            szin = [random.uniform(0.1, 0.9), random.uniform(0.1, 0.9), random.uniform(0.1, 0.9)]
            darab.paint_uniform_color(szin)

            # 3. Forgatásfüggetlen befoglaló doboz (OBB)
            try:
                doboz = darab.get_oriented_bounding_box()
            except Exception:
                doboz = darab.get_axis_aligned_bounding_box()
            doboz.color = (1, 0, 0)

            # 4. Adatok kinyerése (az eredeti méretek alapján)
            extent = doboz.extent if hasattr(doboz, "extent") else doboz.get_extent()
            pontszam = len(darab.points)
            test_id = f"{alapnev}_OBJ_{idx+1:03d}"

            rendezett = sorted(extent)
            if rendezett[0] > 0:
                arany_hossz = rendezett[2] / rendezett[1]
                arany_lapos = rendezett[1] / rendezett[0]
            else:
                arany_hossz, arany_lapos = 1, 1

            if arany_hossz > 2.2:
                kategoria = "Hosszúkás / Rudas"
            elif arany_lapos > 2.5:
                kategoria = "Lapos / Lemezes"
            else:
                kategoria = "Kompakt / Tömbszerű"

            print(f"  ID: {test_id} | Pontok: {pontszam:5d} | Méretek: {extent[0]:.2f} x {extent[1]:.2f} x {extent[2]:.2f} | Kategória: {kategoria}")

            # 5. Excel mentés
            if wb:
                ws.cell(row=2, column=next_col, value=test_id)
                ws.cell(row=3, column=next_col, value=ma)
                ws.cell(row=4, column=next_col, value=fajlnev)
                ws.cell(row=5, column=next_col, value=round(float(extent[0]), 3))
                ws.cell(row=6, column=next_col, value=round(float(extent[1]), 3))
                ws.cell(row=7, column=next_col, value=round(float(extent[2]), 3))
                ws.cell(row=8, column=next_col, value=pontszam)
                ws.cell(row=9, column=next_col, value=kategoria)
                ws.cell(row=10, column=next_col, value="Sikeres azonosítás")
                next_col += 1

            # 6. Eltolás a közös 3D ablakhoz (a dobozt és a tárgyat együtt mozgatjuk)
            darab.translate(eltolas)
            doboz.translate(eltolas)

            osszes_megjelenitendo.append(darab)
            osszes_megjelenitendo.append(doboz)

        # Következő modell kezdőpozíciója (30% térközzel)
        aktualis_x += fajl_szelesseg * 1.3

    except Exception as e:
        print(f"Hiba történt a(z) {fajlnev} feldolgozása közben: {e}\n")

if wb:
    wb.save(excel_fajl)
    print(f"\n>>> Minden eredmény sikeresen elmentve a(z) {excel_fajl} fájlba! <<<")

# Egyetlen közös 3D ablak az összes modellel
if osszes_megjelenitendo:
    o3d.visualization.draw_geometries(
        osszes_megjelenitendo,
        window_name=f"3D Azonosítás - Összes feldolgozott modell ({len(fajlok)} fájl)"
    )