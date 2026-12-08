#!/usr/bin/env python3
"""
Comic pop-art (basado en los diseños de referencia tipo "MY YEAR IN SCIENCE!" /
"GROUP PROJECT"): fondo de puntos halftone, marcos gruesos con sombra dura,
globitos con colita, cajita de narración estilo periódico.
El TEXTO se mantiene EXACTAMENTE igual al de la versión FINAL.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math

SRC = "_comic_smart"
OUT = "_comic_popart"
os.makedirs(OUT, exist_ok=True)
FDIR = "fonts"

def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)

BANGERS = "Bangers-Regular.ttf"
LUCKY = "LuckiestGuy-Regular.ttf"
ELITE = "SpecialElite-Regular.ttf"

# ---------- paleta pop-art ----------
INK = (26, 24, 30)
YELLOW = (255, 214, 51)
RED = (230, 57, 70)
TEAL = (29, 161, 165)
PINK = (255, 92, 138)
PAPER = (255, 252, 244)
CREAM = (255, 245, 219)
BLUE = (43, 108, 176)

# ---------- texto EXACTO de la versión final ----------
CAPTIONS = {
 1: "1. Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited!",
 2: "2. On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning.",
 3: "3. Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring.",
 4: "4. After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous.",
 5: "5. Later, we hurried to finish, but when we fixed one fault, another one appeared. We worked together and we did not give up.",
 6: "6. Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy.",
}

# diálogos: (texto, lado)  lado -> 'L' o 'R'
DIALOGUES = {
 1: [("We made a smart parking\nfor our school!", "L"), ("It looked great!", "R")],
 2: [("First, we tried to\nfinish it!", "L"), ("We worked fast!", "R")],
 3: [("Then, the screen\ndid not turn on!", "L"), ("I saw a bad\ncable!", "R")],
 4: [("After that, the teacher\ncame and told us:\nhurry up!", "L"), ("We were working hard,\nteacher!", "R")],
 5: [("We fixed one error,\nbut another appeared!", "L"), ("We did not\ngive up!", "R")],
 6: [("Finally, we finished\nit on time!", "L"), ("It worked! We felt\nso proud!", "R")],
}

# burbujas decorativas de fondo por panel (estilo pop-art)
DECOR = {1: RED, 2: TEAL, 3: RED, 4: BLUE, 5: PINK, 6: YELLOW}
DECOR2 = {1: YELLOW, 2: YELLOW, 3: TEAL, 4: RED, 5: TEAL, 6: TEAL}


def halftone(size, dot_color, bg_color, step=16, r=4.0):
    """Fondo con trama de puntos (halftone) tipo cómic."""
    w, h = size
    img = Image.new("RGB", (w, h), bg_color)
    d = ImageDraw.Draw(img)
    for y in range(0, h + step, step):
        off = (step // 2) if (y // step) % 2 else 0
        for x in range(0, w + step, step):
            d.ellipse([x + off - r, y - r, x + off + r, y + r], fill=dot_color)
    return img


def rays(size, color_a, color_b, cx=0.5, cy=0.42, n=18):
    """Fondo de rayos diagonales tipo portada de cómic."""
    w, h = size
    img = Image.new("RGB", (w, h), color_a)
    d = ImageDraw.Draw(img)
    cxx, cyy = w * cx, h * cy
    R = int((w ** 2 + h ** 2) ** 0.5) * 2
    for i in range(n):
        if i % 2 == 0:
            a0 = 2 * math.pi * i / n
            a1 = 2 * math.pi * (i + 0.62) / n
            d.polygon([
                (cxx, cyy),
                (cxx + R * math.cos(a0), cyy + R * math.sin(a0)),
                (cxx + R * math.cos(a1), cyy + R * math.sin(a1)),
            ], fill=color_b)
    return img


def rounded_shadow(base, box, radius, fill, outline=INK, width=7, shadow=(0, 0, 0), soff=(10, 10)):
    """Rectángulo redondeado con sombra dura desplazada."""
    d = ImageDraw.Draw(base)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + soff[0], y0 + soff[1], x1 + soff[0], y1 + soff[1]],
                        radius=radius, fill=(150, 150, 150))
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_bubble(base, x, y, text, side, fsize=40):
    """Globito con colita apuntando hacia el centro del panel."""
    d = ImageDraw.Draw(base)
    font = F(BANGERS, fsize)
    lines = text.split("\n")
    maxw = max(d.textlength(l, font=font) for l in lines)
    lh = int(fsize * 1.12)
    pad_x, pad_y = 34, 24
    bw = int(maxw) + pad_x * 2
    bh = len(lines) * lh + pad_y * 2
    x0, y0 = int(x), int(y)
    box = [x0, y0, x0 + bw, y0 + bh]

    # sombra dura
    d.rounded_rectangle([box[0] + 9, box[1] + 9, box[2] + 9, box[3] + 9],
                        radius=bh // 2, fill=(120, 120, 120))
    d.rounded_rectangle(box, radius=bh // 2, fill=PAPER, outline=INK, width=7)

    # colita
    tip_x = x0 + bw + 55 if side == "L" else x0 - 55
    tip_y = y0 + bh + 30
    bx = x0 + bw - 70 if side == "L" else x0 + 70
    d.polygon([(bx - 26, y0 + bh - 12), (bx + 26, y0 + bh - 12), (tip_x, tip_y)],
              fill=PAPER, outline=INK)
    d.polygon([(bx - 20, y0 + bh - 8), (bx + 20, y0 + bh - 8), (tip_x, tip_y - 4)],
              fill=PAPER)
    d.line([(bx - 26, y0 + bh - 12), (bx + 26, y0 + bh - 12)], fill=PAPER, width=7)

    ty = y0 + pad_y
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text((x0 + (bw - tw) / 2, ty), ln, font=font, fill=INK)
        ty += lh
    return bw, bh


def draw_caption(base, box, text, fsize=31):
    """Cajita de narración estilo periódico (papel crema + borde)."""
    d = ImageDraw.Draw(base)
    rounded_shadow(base, box, 18, CREAM, INK, 7, soff=(9, 9))
    font = F(ELITE, fsize)
    x0, y0, x1, y1 = box
    lines = wrap(d, text, font, (x1 - x0) - 72)
    lh = int(fsize * 1.32)
    total = len(lines) * lh
    ty = y0 + ((y1 - y0) - total) / 2 + 2
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text((x0 + ((x1 - x0) - tw) / 2, ty), ln, font=font, fill=INK)
        ty += lh


def starburst(size, points=14, outer=1.0, inner=0.62, fill=YELLOW, outline=INK, w=6):
    ww, hh = size
    img = Image.new("RGBA", (int(ww * 2.2), int(hh * 2.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = img.width / 2, img.height / 2
    rx, ry = ww * outer, hh * outer
    pts = []
    for i in range(points * 2):
        ang = math.pi * i / points - math.pi / 2
        f = 1.0 if i % 2 == 0 else inner
        pts.append((cx + rx * f * math.cos(ang), cy + ry * f * math.sin(ang)))
    d.polygon(pts, fill=fill + (255,), outline=outline + (255,))
    # relleno del borde
    pts2 = []
    for i in range(points * 2):
        ang = math.pi * i / points - math.pi / 2
        f = (0.90 if i % 2 == 0 else inner * 0.93)
        pts2.append((cx + rx * f * math.cos(ang), cy + ry * f * math.sin(ang)))
    d.polygon(pts2, fill=fill + (255,))
    return img


def centered(img, box, shadow=True, shadow_off=(9, 9)):
    """Pega la imagen de panel con marco grueso y sombra dura dentro del box."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    pw, ph = img.size
    scale = min(bw / pw, bh / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    p = img.resize((nw, nh), Image.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    return p, (px, py, nw, nh)


# ============================================================
# 1) PORTADA
# ============================================================
def make_cover():
    W, H = 2200, 1300
    base = rays((W, H), RED, (255, 120, 90), cx=0.30, cy=0.30, n=20)
    # puntos halftone encima en una esquina
    dots = halftone((W, H), (255, 255, 255), (0, 0, 0), step=18, r=4)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-600, 620, 900, 1900], fill=255)
    base.paste(dots, (0, 0), mask)

    # panel ilustrado a la derecha
    img = Image.open(os.path.join(SRC, "panel1.png")).convert("RGB")
    p, (px, py, nw, nh) = centered(img, (1330, 250, 2090, 1080))
    d = ImageDraw.Draw(base)
    d.rectangle([px + 12, py + 12, px + nw + 12, py + nh + 12], fill=(120, 60, 60))
    d.rectangle([px, py, px + nw, py + nh], fill=(255, 255, 255), outline=INK, width=10)
    base.paste(p, (px, py))

    # estrella amarilla con el título
    st = starburst((560, 250), points=16, outer=1.0, inner=0.55)
    base.paste(st, (150 - 120, 120 - 90), st)
    d = ImageDraw.Draw(base)
    f1 = F(BANGERS, 120)
    d.text((190, 175), "THE SMART", font=f1, fill=INK, stroke_width=5, stroke_fill=PAPER)
    f2 = F(LUCKY, 118)
    d.text((175, 285), "PARKING", font=f2, fill=PAPER, stroke_width=8, stroke_fill=INK)
    d.text((215, 420), "PROBLEM", font=f2, fill=YELLOW, stroke_width=8, stroke_fill=INK)

    # cinta de subtítulo
    d.rounded_rectangle([120, 610, 1130, 700], radius=18, fill=INK)
    f3 = F(BANGERS, 52)
    d.text((160, 622), "THE SCHOOL EXHIBITION  ·  TEACHER OLAZARAN'S PROJECT", font=f3, fill=YELLOW)

    # etiqueta Ingles III / WWWS-00
    d.rounded_rectangle([120, 60, 700, 130], radius=14, fill=TEAL, outline=INK, width=6)
    f4 = F(BANGERS, 40)
    d.text((146, 74), "INGLES III  ·  WWWS-00", font=f4, fill=PAPER)

    # recuadro de datos
    d.rounded_rectangle([120, 740, 1130, 1075], radius=22, fill=PAPER, outline=INK, width=8)
    f5 = F(BANGERS, 40)
    f6 = F(ELITE, 30)
    d.text((160, 762), "BY:", font=f5, fill=RED)
    d.line([215, 800, 1090, 800], fill=INK, width=4)
    d.text((160, 820), "GRUPO:", font=f5, fill=RED)
    d.line([355, 858, 620, 858], fill=INK, width=4)
    d.text((680, 820), "FECHA:", font=f5, fill=RED)
    d.line([810, 858, 1090, 858], fill=INK, width=4)
    d.text((160, 880), "DOCENTE EVALUADOR:", font=f5, fill=RED)
    d.line([600, 918, 1090, 918], fill=INK, width=4)
    txt2 = "Actividad 1.7.1 - We tell a school experience with beginning, development and ending, in past simple."
    for i, ln in enumerate(wrap(d, txt2, f6, 930)):
        d.text((160, 950 + i * 38), ln, font=f6, fill=(70, 70, 70))
    d.text((160, 1030), "Made by our team  ·  Final version (with feedback corrections)", font=f6, fill=(110, 110, 110))

    out = os.path.join(OUT, "cover_popart.png")
    base.resize((1650, 975), Image.LANCZOS).save(out)
    print(out)


# ============================================================
# 2) PANELES
# ============================================================
def make_panel(n):
    W, H = 2000, 1400
    base = halftone((W, H), (0, 0, 0), DECOR[n], step=20, r=5)
    dots_overlay = halftone((W, H), DECOR2[n], (0, 0, 0), step=20, r=2)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, W, 150], fill=110)
    md.rectangle([0, H - 150, W, H], fill=110)
    base.paste(dots_overlay, (0, 0), mask)

    d = ImageDraw.Draw(base)
    # número de viñeta en estrella
    sx, sy = 55, 35
    st = starburst((78, 78), points=12, outer=1.0, inner=0.52, fill=YELLOW)
    base.paste(st, (sx, sy), st)
    d = ImageDraw.Draw(base)
    fnum = F(LUCKY, 68)
    tw = d.textlength(str(n), font=fnum)
    cx = sx + st.width / 2
    cy = sy + st.height / 2
    bb = fnum.getbbox(str(n))
    d.text((cx - tw / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]), str(n), font=fnum, fill=INK)

    # etiqueta de etapa
    stage = {1: "BEGINNING", 2: "BEGINNING", 3: "DEVELOPMENT",
             4: "DEVELOPMENT", 5: "DEVELOPMENT", 6: "ENDING"}[n]
    fst = F(BANGERS, 44)
    tw2 = d.textlength(stage, font=fst)
    d.rounded_rectangle([250, 48, 250 + tw2 + 60, 132], radius=12, fill=INK)
    d.text((280, 62), stage, font=fst, fill=YELLOW)

    # marco de la imagen
    box = (150, 175, W - 150, 950)
    img = Image.open(os.path.join(SRC, f"panel{n}.png")).convert("RGB")
    p, (px, py, nw, nh) = centered(img, box)
    d.rectangle([px + 14, py + 14, px + nw + 14, py + nh + 14], fill=(90, 80, 70))
    d.rectangle([px, py, px + nw, py + nh], fill=PAPER, outline=INK, width=12)
    base.paste(p, (px, py))
    d.rectangle([px, py, px + nw, py + nh], outline=INK, width=12)

    # globitos
    for text, side in DIALOGUES[n]:
        fs = 46 if len(text.split("\n")) <= 2 else 42
        fnt = F(BANGERS, fs)
        lines = text.split("\n")
        bw = max(d.textlength(l, font=fnt) for l in lines) + 68
        bh = len(lines) * int(fs * 1.12) + 48
        if side == "L":
            x = 175
        else:
            x = W - 175 - bw
        y = 205 if side == "L" else 205
        draw_bubble(base, x, y, text, side, fs)

    # cajita de narración
    draw_caption(base, (150, 1000, W - 150, 1250), CAPTIONS[n], 32)

    out = os.path.join(OUT, f"panel{n}_popart.png")
    base.save(out)
    print(out)


# ============================================================
# 3) HOJA COMPLETA (2x3)
# ============================================================
def make_sheet():
    panels = [Image.open(os.path.join(OUT, f"panel{i}_popart.png")).convert("RGB") for i in range(1, 7)]
    tw = 830
    th = int(panels[0].height * tw / panels[0].width)
    thumb = [p.resize((tw, th), Image.LANCZOS) for p in panels]
    pad = 26
    W = tw * 2 + pad * 3
    H = th * 3 + pad * 4
    sheet = halftone((W, H), (255, 255, 255), YELLOW, step=16, r=3.4)
    y = pad
    for r in range(3):
        x = pad
        for c in range(2):
            sheet.paste(thumb[r * 2 + c], (x, y))
            x += tw + pad
        y += th + pad
    out = "Historieta_POPART_Completa.jpg"
    sheet.save(out, quality=92)
    print(out, sheet.size)


make_cover()
for i in range(1, 7):
    make_panel(i)
make_sheet()
print("listo pop-art")
