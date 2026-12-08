#!/usr/bin/env python3
"""
Convierte el PDF de TODO en dos versiones donde las vinetas van agrupadas:
  A) 2 hojas: 3 vinetas por hoja (1-2-3 / 4-5-6) + paginas de reflexion,
     mejora/equipo, guion oral y vocabulario.
  B) 1 hoja: las 6 vinetas juntas + las mismas paginas de apoyo.

Cada pagina es apaisada (A4 horizontal). Las vinetas de una hoja van en 2x2
(o 3x2 para las 6) para que se vean grandes y las letras se lean.
"""
import importlib.util, sys, os
from PIL import Image, ImageDraw

spec = importlib.util.spec_from_file_location("bp", "build_pdf_all.py")
bp = importlib.util.module_from_spec(spec)
sys.modules["bp"] = bp
spec.loader.exec_module(bp)

W, H = bp.W, bp.H
INK = bp.INK
PANEL_FILES = [f"_comic_clean/panel{i}_clean.png" for i in range(1, 7)]


def sheet(indices, cols, rows=None):
    """Hoja horizontal con las vinetas indicadas, en cuadricula."""
    page = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=10)

    n = len(indices)
    rows = rows or (1 if n <= 2 else (2 if n <= 6 else 3))
    gap = 24
    m = 30
    cw = (W - 2 * m - gap * (cols - 1)) / cols
    ch = (H - 2 * m - gap * (rows - 1)) / rows

    for k, idx in enumerate(indices):
        r, c = divmod(k, cols)
        im = Image.open(PANEL_FILES[idx - 1]).convert("RGB")
        ar = im.height / im.width
        tw = cw
        th = tw * ar
        if th > ch:
            th = ch
            tw = th / ar
        im = im.resize((int(tw), int(th)), Image.LANCZOS)
        x = m + c * (cw + gap) + (cw - tw) / 2
        y = m + r * (ch + gap) + (ch - th) / 2
        page.paste(im, (int(x), int(y)))
    return page


# ---------- A) 2 hojas de 3 vinetas ----------
h1 = sheet([1, 2, 3], cols=2, rows=2)   # 2 arriba, 1 abajo (mas espacio)
h2 = sheet([4, 5, 6], cols=2, rows=2)

# Para que se vean las 3 parejas iguales: 1a fila 2 vinetas, 2a fila 1 centrada
def sheet3(idxs):
    """2 vinetas arriba (mitad cada una) y 1 abajo a todo el ancho, maximizando tamano."""
    page = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=8)
    gap = 18
    m = 16
    top_h = (H - 2 * m - gap - 18) * 0.46
    bot_h = (H - 2 * m - gap - 18) - top_h
    top_w = (W - 2 * m - gap) / 2

    for k, idx in enumerate(idxs[:2]):
        im = Image.open(PANEL_FILES[idx - 1]).convert("RGB")
        ar = im.height / im.width
        tw = top_w
        th = tw * ar
        if th > top_h:
            th = top_h
            tw = th / ar
        im = im.resize((int(tw), int(th)), Image.LANCZOS)
        x = m + k * (top_w + gap) + (top_w - tw) / 2
        page.paste(im, (int(x), int(m + (top_h - th) / 2)))

    im = Image.open(PANEL_FILES[idxs[2] - 1]).convert("RGB")
    ar = im.height / im.width
    tw = W - 2 * m
    th = tw * ar
    if th > bot_h:
        th = bot_h
        tw = th / ar
    im = im.resize((int(tw), int(th)), Image.LANCZOS)
    x = (W - tw) / 2
    y = m + top_h + gap + (bot_h - th) / 2
    page.paste(im, (int(x), int(y)))
    return page


h1 = sheet3([1, 2, 3])
h2 = sheet3([4, 5, 6])

# ---------- B) 1 hoja con las 6 ----------
h6 = sheet([1, 2, 3, 4, 5, 6], cols=2, rows=3)

# ---------- paginas de apoyo (reutilizadas del generador) ----------
reflection = bp.page_reflection()
improve = bp.page_improvement()
script = bp.text_page("ORAL SCRIPT",
    [(f"PANEL {n} - " + ("BEGINNING" if n <= 2 else ("DEVELOPMENT" if n <= 5 else "ENDING")), bp.ORAL[n])
     for n in range(1, 7)],
    (255, 240, 200), (255, 210, 150), bp.RED)
vocab = bp.page_vocab()

# ---------- PDFs ----------
a_pages = [h1, h2, reflection, improve, script, vocab]
a_pages[0].save("Historieta_2hojas_Vinetas_3xHoja.pdf", save_all=True, append_images=a_pages[1:], resolution=200)

b_pages = [h6, reflection, improve, script, vocab]
b_pages[0].save("Historieta_1hoja_Vinetas_6.pdf", save_all=True, append_images=b_pages[1:], resolution=200)

# JPGs sueltos por si los quiere ver rapido
h1.save("Hoja1_Vinetas_1-3.jpg", quality=93)
h2.save("Hoja2_Vinetas_4-6.jpg", quality=93)
h6.save("Hoja_Completa_6_Vinetas.jpg", quality=93)

print("2hojas:", len(a_pages), "paginas | 1hoja:", len(b_pages), "paginas")
