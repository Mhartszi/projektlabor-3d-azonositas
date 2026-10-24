import open3d as o3d
import numpy as np
import random
import openpyxl
from datetime import datetime
import os

print("Váza modell betöltése és pontfelhő generálása...")
mesh = o3d.io.read_triangle_mesh(r"C:\Users\Mhart\Desktop\Csoportos projektlabor\vaza.stl") 
pcd = mesh.sample_points_poisson_disk(number_of_points=12000)

points = np.asarray(pcd.points)
y_min = points[:, 1].min()
y_max = points[:, 1].max()

darabok_szama = 6
lepes = (y_max - y_min) / darabok_szama

megjelenitendo_elemek = []
excel_fajl = r"C:\Users\Mhart\Desktop\Csoportos projektlabor\Jegyzokonyv.xlsx"

# Excel Betöltése
if os.path.exists(excel_fajl):
    wb = openpyxl.load_workbook(excel_fajl)
    ws = wb.active
    
    # Megkeressük az első üres oszlopot a 2. sorban (Tesztek sora)
    next_col = 2
    while ws.cell(row=2, column=next_col).value is not None:
        next_col += 1
else:
    print(f"Hiba: Nem található a {excel_fajl} a mappában! Kérlek ellenőrizd a nevet.")
    wb = None

print(f"\n--- MODELL SZÉTVÁGÁSA {darabok_szama} DARABRA ÉS EXCEL EXPORTÁLÁS ---")

ma = datetime.now().strftime("%Y.%m.%d")

for i in range(darabok_szama):
    als_hatar = y_min + i * lepes
    fels_hatar = y_min + (i + 1) * lepes
    
    # 1. Bounding box a vágáshoz
    bbox_vag = o3d.geometry.AxisAlignedBoundingBox(
        min_bound=(points[:, 0].min(), als_hatar, points[:, 2].min()),
        max_bound=(points[:, 0].max(), fels_hatar, points[:, 2].max())
    )
    
    darab = pcd.crop(bbox_vag)
    
    # Színezés
    szin = [random.uniform(0, 1), random.uniform(0, 1), random.uniform(0, 1)]
    darab.paint_uniform_color(szin)
    
    # Azonosító doboz a kivágott darab köré
    azonosito_doboz = darab.get_axis_aligned_bounding_box()
    azonosito_doboz.color = (1, 0, 0)
    
    megjelenitendo_elemek.append(darab)
    megjelenitendo_elemek.append(azonosito_doboz)
    
    # Adatok kinyerése, és excelbe mentése
    extent = azonosito_doboz.get_extent()
    pontszam = len(darab.points)
    test_id = f"VAZA_DARAB_{i+1:03d}"
    
    print(f"ID: {test_id} | Pontok: {pontszam:4d} | Kiterjedés (Y): {extent[1]:.2f}")
    
    if wb:
        oszlop = next_col + i
        ws.cell(row=2, column=oszlop, value=test_id)
        ws.cell(row=3, column=oszlop, value=ma)
        ws.cell(row=4, column=oszlop, value="vaza.stl")
        # Méretek kerekítve 3 tizedesjegyre
        ws.cell(row=5, column=oszlop, value=round(extent[0], 3))
        ws.cell(row=6, column=oszlop, value=round(extent[1], 3))
        ws.cell(row=7, column=oszlop, value=round(extent[2], 3))
        ws.cell(row=8, column=oszlop, value=pontszam)
        
        # Szortírozás pontszám/sűrűség alapján
        if pontszam < 1500:
            kategoria = "Kicsi sűrűség"
        elif pontszam > 2500:
            kategoria = "Nagy sűrűség"
        else:
            kategoria = "Közepes sűrűség"
            
        ws.cell(row=9, column=oszlop, value=kategoria)
        ws.cell(row=10, column=oszlop, value="Sikeres azonosítás")

if wb:
    wb.save(excel_fajl)
    print(f"\n>>> Az eredmények sikeresen beírva a(z) {excel_fajl} fájlba! <<<")

print("-----------------------------------\n")

o3d.visualization.draw_geometries(megjelenitendo_elemek, window_name=f"3D Váza - {darabok_szama} Darab Azonosítása")