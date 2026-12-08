#!/usr/bin/env python3
"""
Hojas del comic en pop-art, LIMPIAS y GRANDES.
- 3 vinetas por hoja, en orden, a todo lo ancho (letras mas grandes).
- Version con las 6 en una sola hoja.
Sin portada, sin etiquetas, sin numeros. Texto identico al final.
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




# ============================================================
# ELEMENTOS DE RUBRICA (titulo, reflexion, mejora con feedback)
# ============================================================
def title_band(W):
    """Banda de titulo del comic (portfolio de una hoja, sin ser hoja de presentacion)."""
    H = int(W * 0.215)
    base = halftone((W, H), (255, 190, 120), RED, step=20, r=5)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)

    # estrellas decorativas
    for (cxr, cyr, R, col) in [(0.07, 0.30, 0.075, YELLOW), (0.93, 0.72, 0.060, TEAL)]:
        cx, cy = W * cxr, H * cyr
        pts = []
        n = 12
        for i in range(n * 2):
            ang = math.pi * i / n - math.pi / 2
            f = 1.0 if i % 2 == 0 else 0.55
            pts.append((cx + W * R * f * math.cos(ang), cy + W * R * f * math.sin(ang) * 0.9))
        d.polygon(pts, fill=col, outline=INK)
        pts2 = [(cx + (x - cx) * 0.88, cy + (y - cy) * 0.86) for x, y in pts]
        d.polygon(pts2, fill=col)

    # estrella grande central
    cx, cy = W * 0.5, H * 0.40
    pts = []
    n, R = 22, W * 0.285
    for i in range(n * 2):
        ang = math.pi * i / n - math.pi / 2
        f = 1.0 if i % 2 == 0 else 0.68
        pts.append((cx + R * f * math.cos(ang), cy + R * f * math.sin(ang) * 0.60))
    d.polygon(pts, fill=YELLOW, outline=INK)
    d.polygon([(cx + (x - cx) * 0.90, cy + (y - cy) * 0.84) for x, y in pts], fill=YELLOW)

    # titulo
    ft = F("LuckiestGuy-Regular.ttf", int(H * 0.235))
    for txt, yy in [("THE SMART", H * 0.135), ("PARKING PROBLEM", H * 0.355)]:
        tw = d.textlength(txt, font=ft)
        if tw > W * 0.80:
            ft2 = F("LuckiestGuy-Regular.ttf", int(ft.size * (W * 0.80) / tw))
            tw = d.textlength(txt, font=ft2)
            d.text((W / 2 - tw / 2, yy), txt, font=ft2, fill=YELLOW, stroke_width=10, stroke_fill=INK)
        else:
            d.text((W / 2 - tw / 2, yy), txt, font=ft, fill=YELLOW, stroke_width=10, stroke_fill=INK)

    # subtitulo
    fs = F(BANGERS, int(H * 0.115))
    sub = "The school exhibition - Teacher Olazaran's project"
    tw = d.textlength(sub, font=fs)
    sw = tw + 70
    d.rounded_rectangle([W / 2 - sw / 2, H * 0.615, W / 2 + sw / 2, H * 0.615 + H * 0.115], radius=10, fill=INK)
    d.text((W / 2 - tw / 2, H * 0.625), sub, font=fs, fill=YELLOW)

    # datos del equipo
    fe = F(ELITE, int(H * 0.072))
    l1 = "By: ______________________ ,  ______________________  and  ______________________"
    l2 = "Grupo: _________      Fecha: ______________      Docente: __________________"
    bw = max(d.textlength(l1, font=fe), d.textlength(l2, font=fe)) + 80
    top = H * 0.745
    bh = H * 0.072 * 4.1
    d.rounded_rectangle([W / 2 - bw / 2, top, W / 2 + bw / 2, top + bh],
                        radius=14, fill=PAPER, outline=INK, width=8)
    d.text((W / 2 - bw / 2 + 40, top + H * 0.072 * 0.85), l1, font=fe, fill=INK)
    d.text((W / 2 - bw / 2 + 40, top + H * 0.072 * 2.45), l2, font=fe, fill=INK)
    return base


def label_box(d, x, y, text, color=RED, fs=46):
    f = F(BANGERS, fs)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 60, y + fs + 30], radius=12, fill=color, outline=INK, width=7)
    d.text((x + 30, y + 10), text, font=f, fill=PAPER)
    return tw + 60


def reflection_panel(W):
    """Reflexion (10%) dentro del comic."""
    H = int(W * 0.62)
    base = halftone((W, H), (190, 230, 200), (58, 125, 68), step=20, r=5)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)

    pad = int(W * 0.02)
    label_box(d, pad, pad, "MY REFLECTION", RED, int(W * 0.021))

    items = [
        ("WHAT HAPPENED", "The screen did not turn on because of an error in the wiring. We fixed it ten minutes before the exhibition and we presented our smart parking.", YELLOW),
        ("WHY IT WAS IMPORTANT", "We learned to work under pressure and to check our work carefully, with time against us.", PINK),
        ("WHAT I LEARNED", "When we have a problem, we can fix it if we work together, we stay calm, and we do not give up.", (150, 220, 150)),
        ("HOW I FELT", "At first I felt nervous and worried. In the middle I felt stressed. At the end I felt proud and happy.", (150, 200, 240)),
        ("CONSEQUENCE", "Our project worked very well and many people saw it. I will never forget this day.", (255, 200, 120)),
    ]
    fname = F(BANGERS, int(W * 0.0155))
    fbody = F(ELITE, int(W * 0.0125))
    y = pad + int(W * 0.038)
    rowh = (H - y - pad) / len(items)
    for name, text, col in items:
        d.rounded_rectangle([pad, y, W - pad, y + rowh - 12], radius=16, fill=col, outline=INK, width=7)
        d.text((pad + 26, y + rowh * 0.30), name, font=fname, fill=INK)
        lines = wrap(d, text, fbody, int((W - 2 * pad) * 0.60))
        ty = y + (rowh - 12 - len(lines) * int(W * 0.0165)) / 2
        for ln in lines:
            d.text((pad + int(W * 0.30), ty), ln, font=fbody, fill=INK)
            ty += int(W * 0.0165)
        y += rowh
    return base


def improvement_panel(W):
    """Muestra mejora entre practica inicial y version final (rubrica)."""
    H = int(W * 0.325)
    base = halftone((W, H), (200, 210, 240), (43, 108, 176), step=20, r=5)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)

    pad = int(W * 0.02)
    lb = label_box(d, pad, pad, "HOW WE IMPROVED", YELLOW, int(W * 0.019))
    fs = F(ELITE, int(W * 0.0115))
    d.text((pad + lb + 30, pad + (int(W * 0.019) + 30) / 2 - int(W * 0.006)),
           "Feedback from our teacher and classmates", font=fs, fill=PAPER)

    colw = (W - 3 * pad) / 2
    top = pad + int(W * 0.055)
    hcol = H - top - pad

    d.rounded_rectangle([pad, top, pad + colw, top + hcol], radius=18, fill=PAPER, outline=INK, width=7)
    d.text((pad + 24, top + int(W*0.010)), "FIRST VERSION", font=F(BANGERS, int(W * 0.0155)), fill=RED)
    f = F(ELITE, int(W * 0.0118))
    y = top + int(W * 0.036)
    for ln in ["We repeated 'and' many times.", "We forgot the connectors.",
               "Some past verbs were wrong.", "The story was not in order."]:
        for sub in wrap(d, ln, f, int(colw - 60)):
            d.text((pad + 26, y), sub, font=f, fill=INK)
            y += int(W * 0.0170)

    x2 = pad * 2 + colw
    d.rounded_rectangle([x2, top, x2 + colw, top + hcol], radius=18, fill=(226, 246, 220), outline=INK, width=7)
    d.text((x2 + 24, top + int(W*0.010)), "FINAL VERSION", font=F(BANGERS, int(W * 0.0155)), fill=(40, 110, 50))
    y = top + int(W * 0.036)
    for ln in ["We added First, Then, After that, Later, Finally.",
               "We corrected had, made, saw, felt, came, won.",
               "We organized: beginning, development, ending.",
               "We practiced the oral narration."]:
        for sub in wrap(d, ln, f, int(colw - 60)):
            d.text((x2 + 26, y), sub, font=f, fill=INK)
            y += int(W * 0.0170)
    return base


def credits_panel(W):
    """Nombres y roles (interaccion / trabajo colaborativo)."""
    H = int(W * 0.115)
    base = halftone((W, H), (255, 220, 240), PINK, step=20, r=5)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)
    pad = int(W * 0.02)
    lb = label_box(d, pad, int(H * 0.22), "OUR TEAM", TEAL, int(W * 0.017))

    f = F(ELITE, int(W * 0.0125))
    x = pad + lb + 40
    maxw = W - pad - x
    y = int(H * 0.20)
    for ln in ["[Nombre 1] drew panels 1-2  -  [Nombre 2] wrote the text  -  [Nombre 3] presented and checked the verbs.",
               "We listened to each other and we corrected the errors together."]:
        for sub in wrap(d, ln, f, maxw):
            d.text((x, y), sub, font=f, fill=INK)
            y += int(W * 0.0175)
    return base


WIDE = 2500  # ancho de las hojas de 3

def stack_items(items, W, gap=44, border=14):
    H = sum(i.height for i in items) + gap * (len(items) - 1) + 2 * 40
    page = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=border)
    y = 40
    for it in items:
        page.paste(it, (0, y))
        y += it.height + gap
    return page


# ---------- hoja 1: titulo + 1,2,3 ----------
h1 = stack_items([title_band(WIDE)] + [make_panel(n, WIDE) for n in (1, 2, 3)], WIDE)
h1.save(os.path.join(OUT, "hoja1_1-3_grande.png"))
h1.save("Hoja1_Vinetas_1-3.jpg", quality=93)

# ---------- hoja 2: 4,5,6 + reflexion + mejora + equipo ----------
h2 = stack_items([make_panel(n, WIDE) for n in (4, 5, 6)]
                 + [reflection_panel(WIDE), improvement_panel(WIDE), credits_panel(WIDE)], WIDE)
h2.save(os.path.join(OUT, "hoja2_4-6_grande.png"))
h2.save("Hoja2_Vinetas_4-6.jpg", quality=93)

# ---------- las 6 en una hoja ----------
W6 = 3200
COL = (W6 - 40 * 2 - 40) // 2
p6 = [make_panel(n, COL, fs_scale=COL / 1800 * 0.92) for n in range(1, 7)]
th = p6[0].height
items6 = [title_band(W6)]
rows = 3
grid = Image.new("RGB", (W6, title_band(W6).height + rows * (th + 44) + reflection_panel(W6).height + 40 * 4 + 80), (255, 255, 255))
dg = ImageDraw.Draw(grid)
dg.rectangle([0, 0, W6 - 1, grid.height - 1], outline=INK, width=14)
y = 40
tb = title_band(W6)
grid.paste(tb, (0, y)); y += tb.height + 44
for r in range(rows):
    x = 40
    for c in range(2):
        grid.paste(p6[r * 2 + c], (x, y))
        x += COL + 40
    y += th + 44
rp = reflection_panel(W6)
grid.paste(rp, (0, y))
grid.save(os.path.join(OUT, "hoja_6_grande.png"))
grid.save("Hoja_Completa_6_Vinetas.jpg", quality=93)

# ---------- PDFs ----------
h1.save("Historieta_Ingles_III_POPART_2hojas.pdf", save_all=True, append_images=[h2], resolution=180)
grid.save("Historieta_Ingles_III_POPART_6en1.pdf", resolution=180)

print("hoja1", h1.size, "hoja2", h2.size, "6en1", grid.size)
