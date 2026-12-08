#!/usr/bin/env python3
"""
ARCHIVO UNICO DEFINITIVO: un solo PDF con TODO el trabajo.
  Pagina 1: titulo + datos + vinetas 1, 2, 3  (3 vinetas en una hoja)
  Pagina 2: vinetas 4, 5, 6 + reflexion + como mejoramos + equipo
  Pagina 3: guion oral (las 6 vinetas)
  Pagina 4: vocabulario + tabla de la rubrica
Si no existen las hojas, se generan.
"""
import os, importlib.util, sys
from PIL import Image

# genera las hojas largas (y los PNG) si hace falta
if not os.path.exists("_comic_clean/hoja1_1-3_grande.png"):
    spec = importlib.util.spec_from_file_location("mcs", "make_clean_sheets.py")
    mcs = importlib.util.module_from_spec(spec)
    sys.modules["mcs"] = mcs
    spec.loader.exec_module(mcs)

spec2 = importlib.util.spec_from_file_location("f2", "build_pdf_final2.py")
f2 = importlib.util.module_from_spec(spec2)
sys.modules["f2"] = f2
spec2.loader.exec_module(f2)

pages = [
    Image.open("_comic_clean/hoja1_1-3_grande.png").convert("RGB"),
    Image.open("_comic_clean/hoja2_4-6_grande.png").convert("RGB"),
    f2.script_page.convert("RGB"),
    f2.vocab_page.convert("RGB"),
]

OUT = "Historieta_Ingles_III_FINAL.pdf"
pages[0].save(OUT, save_all=True, append_images=pages[1:], resolution=200, title="The Smart Parking Problem")
print("OK ->", OUT)
print("paginas:", len(pages))
for i, p in enumerate(pages, 1):
    print(f"  p{i}: {p.size[0]}x{p.size[1]} px  ({p.size[0]/200:.1f} x {p.size[1]/200:.1f} in)")
print("tamano:", round(os.path.getsize(OUT)/1024/1024, 1), "MB")
