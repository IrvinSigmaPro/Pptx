#!/usr/bin/env python3
"""
Comic pop-art LIMPIO (sin portada, sin etiquetas tipo INGLES III / WWWS-00 /
BEGINNING / DEVELOPMENT / ENDING ni numeros en estrella).
Solo el dibujo, los globitos de dialogo y la cajita de narracion.
El TEXTO es exactamente el mismo de la version FINAL.
"""
from PIL import Image, ImageDraw, ImageFont
import os, math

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
GREEN = (58, 125, 68)


def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


BANGERS = "Bangers-Regular.ttf"
LUCKY = "LuckiestGuy-Regular.ttf"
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
BG2 = {1: (255, 190, 120), 2: (255, 230, 140), 3: (255, 200, 140), 4: (170, 210, 240), 5: (255, 200, 220), 6: (255, 245, 190)}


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


def bubble(base, x, y, text, side, fsize=40):
    d = ImageDraw.Draw(base)
    font = F(BANGERS, fsize)
    lines = text.split("\n")
    maxw = max(d.textlength(l, font=font) for l in lines)
    lh = int(fsize * 1.12)
    bw = int(maxw) + 68
    bh = len(lines) * lh + 48
    box = [int(x), int(y), int(x) + bw, int(y) + bh]
    d.rounded_rectangle([box[0] + 9, box[1] + 9, box[2] + 9, box[3] + 9], radius=bh // 2, fill=(110, 105, 100))
    d.rounded_rectangle(box, radius=bh // 2, fill=PAPER, outline=INK, width=7)
    tip_x = box[2] + 55 if side == "L" else box[0] - 55
    tip_y = box[3] + 30
    bx = box[2] - 70 if side == "L" else box[0] + 70
    d.polygon([(bx - 26, box[3] - 12), (bx + 26, box[3] - 12), (tip_x, tip_y)], fill=PAPER, outline=INK)
    d.polygon([(bx - 20, box[3] - 8), (bx + 20, box[3] - 8), (tip_x, tip_y - 4)], fill=PAPER)
    d.line([(bx - 26, box[3] - 12), (bx + 26, box[3] - 12)], fill=PAPER, width=7)
    ty = box[1] + 24
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text((box[0] + (bw - tw) / 2, ty), ln, font=font, fill=INK)
        ty += lh


def make_panel(n, W=1800, H=1330):
    base = halftone((W, H), BG2[n], BG[n], step=20, r=4.5)
    d = ImageDraw.Draw(base)

    box = (60, 60, W - 60, 1030)
    img = Image.open(os.path.join(SRC, f"panel{n}.png")).convert("RGB")
    pw, ph = img.size
    s = min((box[2] - box[0]) / pw, (box[3] - box[1]) / ph)
    nw, nh = int(pw * s), int(ph * s)
    px = box[0] + (box[2] - box[0] - nw) // 2
    py = box[1] + (box[3] - box[1] - nh) // 2
    p = img.resize((nw, nh), Image.LANCZOS)
    d.rectangle([px + 13, py + 13, px + nw + 13, py + nh + 13], fill=(95, 85, 75))
    d.rectangle([px, py, px + nw, py + nh], fill=PAPER)
    base.paste(p, (px, py))
    d.rectangle([px, py, px + nw, py + nh], outline=INK, width=11)

    # globitos pegados al marco de la imagen
    for i, (text, side) in enumerate(DIALOGUES[n]):
        fs = 46 if len(text.split("\n")) <= 2 else 42
        fnt = F(BANGERS, fs)
        lines = text.split("\n")
        bw = max(d.textlength(l, font=fnt) for l in lines) + 68
        x = px + 26 if side == "L" else px + nw - 26 - bw
        bubble(base, x, py + 26, text, side, fs)

    # cajita de narracion (papel crema)
    cb = (60, 1060, W - 60, 1270)
    d.rounded_rectangle([cb[0] + 9, cb[1] + 9, cb[2] + 9, cb[3] + 9], radius=18, fill=(150, 145, 140))
    d.rounded_rectangle(cb, radius=18, fill=CREAM, outline=INK, width=8)
    font = F(ELITE, 31)
    lines = wrap(d, CAPTIONS[n], font, (cb[2] - cb[0]) - 80)
    lh = 41
    total = len(lines) * lh
    ty = cb[1] + ((cb[3] - cb[1]) - total) / 2 + 2
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text((cb[0] + ((cb[2] - cb[0]) - tw) / 2, ty), ln, font=font, fill=INK)
        ty += lh

    out = os.path.join(OUT, f"panel{n}_clean.png")
    base.save(out)
    return out


def compose(panels, layout, W=2480, margin=70, gap=45):
    """layout: lista de filas; cada fila = lista de indices (0-based) repartidos en el ancho."""
    imgs = [Image.open(p).convert("RGB") for p in panels]
    ar = imgs[0].height / imgs[0].width

    rows_h = []
    for row in layout:
        w = (W - 2 * margin - gap * (len(row) - 1)) / len(row)
        rows_h.append(int(w * ar))
    H = margin * 2 + sum(rows_h) + gap * (len(layout) - 1)

    page = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.rectangle([12, 12, W - 13, H - 13], outline=INK, width=8)

    y = margin
    for ri, row in enumerate(layout):
        w = (W - 2 * margin - gap * (len(row) - 1)) / len(row)
        h = rows_h[ri]
        x = margin
        for idx in row:
            im = imgs[idx].resize((int(w), int(h)), Image.LANCZOS)
            page.paste(im, (int(x), int(y)))
            x += w + gap
        y += h + gap
    return page


PANELS = [make_panel(i) for i in range(1, 7)]

# --- Hoja 1: vinetas 1,2,3 (dos arriba, una grande abajo) ---
p1 = compose(PANELS, [[0, 1], [2]])
p1.save(os.path.join(OUT, "hoja1_vinetas_1-3.png"))
# --- Hoja 2: vinetas 4,5,6 ---
p2 = compose(PANELS, [[3, 4], [5]])
p2.save(os.path.join(OUT, "hoja2_vinetas_4-6.png"))
# --- Las 6 en una hoja (2 columnas x 3 filas) ---
p6 = compose(PANELS, [[0, 1], [2, 3], [4, 5]])
p6.save(os.path.join(OUT, "hoja_completa_6_vinetas.png"))

# PDF con las dos hojas + la de 6
p1.save("Historieta_Ingles_III_POPART_2hojas.pdf", save_all=True, append_images=[p2], resolution=200)
p6.save("Historieta_Ingles_III_POPART_6en1.pdf", resolution=200)
p1.save("Hoja1_Vinetas_1-3.jpg", quality=93)
p2.save("Hoja2_Vinetas_4-6.jpg", quality=93)
p6.save("Hoja_Completa_6_Vinetas.jpg", quality=93)

print("hoja1", p1.size)
print("hoja2", p2.size)
print("6en1", p6.size)
