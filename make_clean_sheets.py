#!/usr/bin/env python3
"""
Hojas del comic en pop-art, LIMPIAS y GRANDES.
- 3 vinetas por hoja, en orden, a todo lo ancho (letras mas grandes).
- Version con las 6 en una sola hoja.
Sin portada, sin etiquetas, sin numeros. Texto identico al final.
"""
from PIL import Image, ImageDraw, ImageFont
import os

SRC = "_comic_smart"
OUT = "_comic_clean"
os.makedirs(OUT, exist_ok=True)
FDIR = "fonts"

INK = (26, 24, 30)
YELLOW = (255, 214, 51)
RED = (230, 57, 70)
TEAL = (29, 161, 165)
PINK = (255, 92, 138)
PAPER = (255, 252, 244)
CREAM = (255, 245, 219)
BLUE = (43, 108, 176)


def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


BANGERS = "Bangers-Regular.ttf"
ELITE = "SpecialElite-Regular.ttf"

CAPTIONS = {
 1: "Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited!",
 2: "On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning.",
 3: "Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring.",
 4: "After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous.",
 5: "Later, we hurried to finish, but when we fixed one fault, another one appeared. We worked together and we did not give up.",
 6: "Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy.",
}

DIALOGUES = {
 1: [("We made a smart parking\nfor our school!", "L"), ("It looked great!", "R")],
 2: [("First, we tried to\nfinish it!", "L"), ("We worked fast!", "R")],
 3: [("Then, the screen\ndid not turn on!", "L"), ("I saw a bad\ncable!", "R")],
 4: [("After that, the teacher\ncame and told us:\nhurry up!", "L"), ("We were working hard,\nteacher!", "R")],
 5: [("We fixed one error,\nbut another appeared!", "L"), ("We did not\ngive up!", "R")],
 6: [("Finally, we finished\nit on time!", "L"), ("It worked! We felt\nso proud!", "R")],
}

BG = {1: RED, 2: TEAL, 3: RED, 4: BLUE, 5: PINK, 6: YELLOW}
BG2 = {1: (255, 190, 120), 2: (255, 230, 140), 3: (255, 200, 140),
       4: (170, 210, 240), 5: (255, 200, 220), 6: (255, 245, 190)}


def halftone(size, dot, bg, step=20, r=5):
    w, h = size
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    for y in range(0, h + step, step):
        off = (step // 2) if (y // step) % 2 else 0
        for x in range(0, w + step, step):
            d.ellipse([x + off - r, y - r, x + off + r, y + r], fill=dot)
    return img


def wrap(draw, text, font, max_w):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def bubble(base, box_x, box_y, text, side, bw, fsize):
    d = ImageDraw.Draw(base)
    font = F(BANGERS, fsize)
    lines = text.split("\n")
    lh = int(fsize * 1.12)
    bh = len(lines) * lh + int(fsize * 1.1)
    x0, y0 = int(box_x), int(box_y)
    x1, y1 = x0 + int(bw), y0 + bh
    rad = bh // 2
    d.rounded_rectangle([x0 + 10, y0 + 10, x1 + 10, y1 + 10], radius=rad, fill=(110, 105, 100))
    d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=PAPER, outline=INK, width=8)
    tip_x = x1 + int(fsize * 1.3) if side == "L" else x0 - int(fsize * 1.3)
    tip_y = y1 + int(fsize * 0.7)
    bx = x1 - int(fsize * 1.7) if side == "L" else x0 + int(fsize * 1.7)
    d.polygon([(bx - 30, y1 - 14), (bx + 30, y1 - 14), (tip_x, tip_y)], fill=PAPER, outline=INK)
    d.polygon([(bx - 23, y1 - 9), (bx + 23, y1 - 9), (tip_x, tip_y - 5)], fill=PAPER)
    d.line([(bx - 30, y1 - 14), (bx + 30, y1 - 14)], fill=PAPER, width=8)
    ty = y0 + int(fsize * 0.5)
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text((x0 + (bw - tw) / 2, ty), ln, font=font, fill=INK)
        ty += lh


def make_panel(n, W, fs_scale=1.0, margin=0):
    """Panel a todo lo ancho W. fs_scale agranda letras."""
    img = Image.open(os.path.join(SRC, f"panel{n}.png")).convert("RGB")
    pw, ph = img.size
    img_w = W - 2 * margin
    img_h = int(img_w * ph / pw)

    dlg = int(W * 0.0285 * fs_scale)
    cap = int(W * 0.0218 * fs_scale)
    pad = int(W * 0.022)

    cap_font = F(ELITE, cap)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    cap_lines = wrap(tmp, CAPTIONS[n], cap_font, img_w - 2 * pad)
    cap_h = len(cap_lines) * int(cap * 1.32) + int(cap * 1.5)

    H = img_h + int(W * 0.018) + cap_h + 2 * margin
    base = halftone((W, H), BG2[n], BG[n], step=20, r=5)
    d = ImageDraw.Draw(base)

    x0 = margin
    y0 = margin
    d.rectangle([x0 + 14, y0 + 14, x0 + img_w + 14, y0 + img_h + 14], fill=(95, 85, 75))
    d.rectangle([x0, y0, x0 + img_w, y0 + img_h], fill=PAPER)
    base.paste(img.resize((img_w, img_h), Image.LANCZOS), (x0, y0))
    d.rectangle([x0, y0, x0 + img_w, y0 + img_h], outline=INK, width=12)

    # globitos
    d2 = ImageDraw.Draw(base)
    for text, side in DIALOGUES[n]:
        lines = text.split("\n")
        fnt = F(BANGERS, dlg)
        bw = max(d2.textlength(l, font=fnt) for l in lines) + int(dlg * 1.5)
        bx = x0 + pad if side == "L" else x0 + img_w - pad - bw
        bubble(base, bx, y0 + pad, text, side, bw, dlg)

    # cajita de narracion
    cy = y0 + img_h + int(W * 0.018)
    box = (x0, cy, x0 + img_w, cy + cap_h)
    d.rounded_rectangle([box[0] + 11, box[1] + 11, box[2] + 11, box[3] + 11], radius=22, fill=(150, 145, 140))
    d.rounded_rectangle(box, radius=22, fill=CREAM, outline=INK, width=9)
    total = len(cap_lines) * int(cap * 1.32)
    ty = cy + (cap_h - total) / 2 + 2
    for ln in cap_lines:
        tw = d.textlength(ln, font=cap_font)
        d.text((x0 + (img_w - tw) / 2, ty), ln, font=cap_font, fill=INK)
        ty += int(cap * 1.32)
    return base


def stack(panels, W, gap=44, border=14):
    H = sum(p.height for p in panels) + gap * (len(panels) - 1) + 2 * 40
    page = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=border)
    y = 40
    for p in panels:
        page.paste(p, (0, y))
        y += p.height + gap
    return page


WIDE = 2500  # ancho de las hojas de 3

# ---------- hojas de 3, en orden, a todo lo ancho ----------
h1 = stack([make_panel(n, WIDE) for n in (1, 2, 3)], WIDE)
h1.save(os.path.join(OUT, "hoja1_1-3_grande.png"))
h1.save("Hoja1_Vinetas_1-3.jpg", quality=93)

h2 = stack([make_panel(n, WIDE) for n in (4, 5, 6)], WIDE)
h2.save(os.path.join(OUT, "hoja2_4-6_grande.png"))
h2.save("Hoja2_Vinetas_4-6.jpg", quality=93)

# ---------- las 6 en una hoja (2 columnas) ----------
W6 = 3200
COL = (W6 - 40 * 2 - 40) // 2
p6 = [make_panel(n, COL, fs_scale=COL / 1800 * 0.92) for n in range(1, 7)]
th = p6[0].height
grid = Image.new("RGB", (W6, th * 3 + 40 * 2 + 44 * 2 + 80), (255, 255, 255))
dg = ImageDraw.Draw(grid)
dg.rectangle([0, 0, W6 - 1, grid.height - 1], outline=INK, width=14)
y = 40
for r in range(3):
    x = 40
    for c in range(2):
        grid.paste(p6[r * 2 + c], (x, y))
        x += COL + 40
    y += th + 44
grid.save(os.path.join(OUT, "hoja_6_grande.png"))
grid.save("Hoja_Completa_6_Vinetas.jpg", quality=93)

# ---------- PDFs ----------
h1.save("Historieta_Ingles_III_POPART_2hojas.pdf", save_all=True, append_images=[h2], resolution=180)
grid.save("Historieta_Ingles_III_POPART_6en1.pdf", resolution=180)

print("hoja1", h1.size, "hoja2", h2.size, "6en1", grid.size)
