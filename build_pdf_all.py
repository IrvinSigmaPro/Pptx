#!/usr/bin/env python3
"""
Un solo PDF con TODO el trabajo (formato apaisado, una pagina por elemento):
  1. Titulo + datos + vinetta 1
  2-6. Vinetas 2 a 6
  7. Reflexion
  8. Como mejoramos + equipo
  9. Guion oral (por vinetta)
 10. Vocabulario + resumen de rubrica
"""
from PIL import Image, ImageDraw, ImageFont
import os, math

SRC = "_comic_smart"
OUTDIR = "_comic_pdf"
os.makedirs(OUTDIR, exist_ok=True)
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

W, H = 2200, 1700  # A4 apaisado a ~200 dpi


def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


BANG = "Bangers-Regular.ttf"
ELITE = "SpecialElite-Regular.ttf"
LUCKY = "LuckiestGuy-Regular.ttf"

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

ORAL = {
 1: "Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited.",
 2: "On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning. We worked fast, but it was not enough.",
 3: "Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring.",
 4: "After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous because we had very little time.",
 5: "Later, we hurried to finish, but when we fixed one fault, another one appeared. But we worked together and we did not give up.",
 6: "Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy. It was the best day!",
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


def wrap(d, text, font, max_w):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def bubble(base, bx, by, bw, text, side, fs):
    d = ImageDraw.Draw(base)
    font = F(BANG, fs)
    lines = text.split("\n")
    lh = int(fs * 1.12)
    bh = len(lines) * lh + int(fs * 1.05)
    x0, y0, x1, y1 = int(bx), int(by), int(bx + bw), int(by + bh)
    rad = bh // 2
    d.rounded_rectangle([x0 + 9, y0 + 9, x1 + 9, y1 + 9], radius=rad, fill=(110, 105, 100))
    d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=PAPER, outline=INK, width=7)
    tip_x = x1 + int(fs * 1.25) if side == "L" else x0 - int(fs * 1.25)
    tip_y = y1 + int(fs * 0.65)
    bxx = x1 - int(fs * 1.6) if side == "L" else x0 + int(fs * 1.6)
    d.polygon([(bxx - 26, y1 - 12), (bxx + 26, y1 - 12), (tip_x, tip_y)], fill=PAPER, outline=INK)
    d.polygon([(bxx - 20, y1 - 7), (bxx + 20, y1 - 7), (tip_x, tip_y - 5)], fill=PAPER)
    d.line([(bxx - 26, y1 - 12), (bxx + 26, y1 - 12)], fill=PAPER, width=7)
    ty = y0 + int(fs * 0.48)
    for ln in lines:
        tw = d.textlength(ln, font=font)
        d.text((x0 + (bw - tw) / 2, ty), ln, font=font, fill=INK)
        ty += lh


def label(d, x, y, text, color=RED, fs=40):
    f = F(BANG, fs)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 48, y + fs + 24], radius=10, fill=color, outline=INK, width=6)
    d.text((x + 24, y + 8), text, font=f, fill=PAPER)
    return tw + 48


def page_panel(n, with_title=False):
    page = halftone((W, H), BG2[n], BG[n], step=20, r=4.5)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)

    m = 34
    y = m
    if with_title:
        th = 520
        band = halftone((W - 2 * m, th), (255, 190, 120), RED, step=18, r=4)
        db = ImageDraw.Draw(band)
        db.rectangle([0, 0, band.width - 1, band.height - 1], outline=INK, width=10)
        cx, cy = band.width * 0.5, th * 0.40
        pts = []
        nn, R = 24, band.width * 0.30
        for i in range(nn * 2):
            ang = math.pi * i / nn - math.pi / 2
            f = 1.0 if i % 2 == 0 else 0.68
            pts.append((cx + R * f * math.cos(ang), cy + R * f * math.sin(ang) * 0.62))
        db.polygon(pts, fill=YELLOW, outline=INK)
        db.polygon([(cx + (x - cx) * 0.90, cy + (yy - cy) * 0.84) for x, yy in pts], fill=YELLOW)

        ft = F(LUCKY, 92)
        for txt, yy in [("THE SMART", th * 0.06), ("PARKING PROBLEM", th * 0.31)]:
            tw = db.textlength(txt, font=ft)
            if tw > band.width * 0.80:
                ftx = F(LUCKY, int(ft.size * band.width * 0.80 / tw))
                tw = db.textlength(txt, font=ftx)
                db.text((band.width / 2 - tw / 2, yy), txt, font=ftx, fill=YELLOW, stroke_width=8, stroke_fill=INK)
            else:
                db.text((band.width / 2 - tw / 2, yy), txt, font=ft, fill=YELLOW, stroke_width=8, stroke_fill=INK)
        fs = F(BANG, 42)
        sub = "The school exhibition - Teacher Olazaran's project"
        tw = db.textlength(sub, font=fs)
        db.rounded_rectangle([band.width / 2 - tw / 2 - 26, th * 0.585, band.width / 2 + tw / 2 + 26, th * 0.700],
                             radius=8, fill=INK)
        db.text((band.width / 2 - tw / 2, th * 0.600), sub, font=fs, fill=YELLOW)
        fe = F(ELITE, 26)
        l1 = "By: _______________________  ,  _______________________  and  _______________________"
        l2 = "Grupo: __________      Fecha: ______________      Docente: ___________________"
        bw = max(db.textlength(l1, font=fe), db.textlength(l2, font=fe)) + 70
        btop = th * 0.700 + 12
        db.rounded_rectangle([band.width / 2 - bw / 2, btop, band.width / 2 + bw / 2, btop + 90],
                             radius=10, fill=PAPER, outline=INK, width=6)
        db.text((band.width / 2 - bw / 2 + 34, btop + 14), l1, font=fe, fill=INK)
        db.text((band.width / 2 - bw / 2 + 34, btop + 52), l2, font=fe, fill=INK)
        page.paste(band, (m, y))
        y += th + 22

    # area para imagen + caption
    avail_h = H - y - m
    img_w = W - 2 * m
    img_h = int(img_w * 768 / 1408)
    cap_h = 210
    if img_h + cap_h + 26 > avail_h:
        img_h = avail_h - cap_h - 26
        img_w = int(img_h * 1408 / 768)
    x0 = (W - img_w) // 2

    img = Image.open(os.path.join(SRC, f"panel{n}.png")).convert("RGB").resize((img_w, img_h), Image.LANCZOS)
    d.rectangle([x0 + 12, y + 12, x0 + img_w + 12, y + img_h + 12], fill=(95, 85, 75))
    d.rectangle([x0, y, x0 + img_w, y + img_h], fill=PAPER)
    page.paste(img, (x0, y))
    d.rectangle([x0, y, x0 + img_w, y + img_h], outline=INK, width=11)

    fs = int(img_w * 0.031)
    for text, side in DIALOGUES[n]:
        lines = text.split("\n")
        fnt = F(BANG, fs)
        bw = max(d.textlength(l, font=fnt) for l in lines) + int(fs * 1.4)
        bx = x0 + 26 if side == "L" else x0 + img_w - 26 - bw
        bubble(page, bx, y + 26, bw, text, side, fs)

    # caption
    cy = y + img_h + 26
    cb = (x0, cy, x0 + img_w, cy + min(cap_h, H - cy - m))
    d.rounded_rectangle([cb[0] + 10, cb[1] + 10, cb[2] + 10, cb[3] + 10], radius=18, fill=(150, 145, 140))
    d.rounded_rectangle(cb, radius=18, fill=CREAM, outline=INK, width=8)
    cf = F(ELITE, 33)
    lines = wrap(d, CAPTIONS[n], cf, (cb[2] - cb[0]) - 70)
    lh = 44
    ty = cb[1] + ((cb[3] - cb[1]) - len(lines) * lh) / 2 + 2
    for ln in lines:
        tw = d.textlength(ln, font=cf)
        d.text((cb[0] + ((cb[2] - cb[0]) - tw) / 2, ty), ln, font=cf, fill=INK)
        ty += lh
    return page


def page_reflection():
    page = halftone((W, H), (190, 230, 200), GREEN, step=20, r=5)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)
    m = 50
    label(d, m, m, "MY REFLECTION", RED, 46)

    items = [
        ("WHAT HAPPENED", "The screen did not turn on because of an error in the wiring. We fixed it ten minutes before the exhibition and we presented our smart parking.", YELLOW),
        ("WHY IT WAS IMPORTANT", "We learned to work under pressure and to check our work carefully, with time against us.", PINK),
        ("WHAT I LEARNED", "When we have a problem, we can fix it if we work together, we stay calm, and we do not give up.", (150, 220, 150)),
        ("HOW I FEEL" .replace("FEEL", "FELT"), "At first I felt nervous and worried. In the middle I felt stressed. At the end I felt proud and happy.", (150, 200, 240)),
        ("CONSEQUENCE", "Our project worked very well and many people saw it. I will never forget this day.", (255, 200, 120)),
    ]
    top = m + 110
    hgt = (H - top - m) / len(items)
    fname = F(BANG, 34)
    fbody = F(ELITE, 30)
    for i, (name, text, col) in enumerate(items):
        y = top + i * hgt
        d.rounded_rectangle([m, y, W - m, y + hgt - 16], radius=16, fill=col, outline=INK, width=7)
        d.text((m + 26, y + (hgt - 16) / 2 - 20), name, font=fname, fill=INK)
        lines = wrap(d, text, fbody, int((W - 2 * m) * 0.62))
        ty = y + ((hgt - 16) - len(lines) * 40) / 2
        for ln in lines:
            d.text((m + int(W * 0.31), ty), ln, font=fbody, fill=INK)
            ty += 40
    return page


def page_improvement():
    page = halftone((W, H), (200, 210, 240), BLUE, step=20, r=5)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)
    m = 50
    lb = label(d, m, m, "HOW WE IMPROVED", YELLOW, 44)
    d.text((m + lb + 26, m + 12), "Feedback from our teacher and classmates", font=F(ELITE, 27), fill=PAPER)

    top = m + 110
    colw = (W - 3 * m) / 2
    hcol = 470
    d.rounded_rectangle([m, top, m + colw, top + hcol], radius=18, fill=PAPER, outline=INK, width=7)
    d.text((m + 26, top + 20), "FIRST VERSION", font=F(BANG, 40), fill=RED)
    f = F(ELITE, 28)
    y = top + 92
    for ln in ["We repeated 'and' many times.", "We forgot the connectors.",
               "Some past verbs were wrong.", "The story was not in order."]:
        for sub in wrap(d, ln, f, int(colw - 60)):
            d.text((m + 28, y), sub, font=f, fill=INK)
            y += 40

    x2 = m * 2 + colw
    d.rounded_rectangle([x2, top, x2 + colw, top + hcol], radius=18, fill=(226, 246, 220), outline=INK, width=7)
    d.text((x2 + 26, top + 20), "FINAL VERSION", font=F(BANG, 40), fill=(40, 110, 50))
    y = top + 92
    for ln in ["We added First, Then, After that, Later, Finally.",
               "We corrected had, made, saw, felt, came, won.",
               "We organized: beginning, development, ending.",
               "We practiced the oral narration."]:
        for sub in wrap(d, ln, f, int(colw - 60)):
            d.text((x2 + 28, y), sub, font=f, fill=INK)
            y += 40

    # equipo
    y2 = top + hcol + 40
    d.rounded_rectangle([m, y2, W - m, H - m], radius=18, fill=(255, 225, 240), outline=INK, width=7)
    label(d, m + 26, y2 + 24, "OUR TEAM", TEAL, 36)
    f2 = F(ELITE, 28)
    yy = y2 + 96
    for ln in ["[Nombre 1] drew panels 1-2   -   [Nombre 2] wrote the text   -   [Nombre 3] presented and checked the verbs.",
               "We listened to each other and we corrected the errors together."]:
        for sub in wrap(d, ln, f2, W - 2 * m - 120):
            d.text((m + 56, yy), sub, font=f2, fill=INK)
            yy += 40
    return page


def text_page(title, blocks, bgcol, dotcol, labelcol):
    """Pagina de texto: title + lista de (subtitulo, parrafo)."""
    page = halftone((W, H), dotcol, bgcol, step=20, r=5)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)
    m = 50
    label(d, m, m, title, labelcol, 44)
    d.rounded_rectangle([m, m + 100, W - m, H - m], radius=20, fill=PAPER, outline=INK, width=8)
    y = m + 140
    fh = F(BANG, 38)
    fb = F(ELITE, 31)
    for head, body in blocks:
        d.text((m + 44, y), head, font=fh, fill=labelcol)
        y += 52
        for ln in wrap(d, body, fb, W - 2 * m - 120):
            d.text((m + 48, y), ln, font=fb, fill=INK)
            y += 42
        y += 30
    return page


# ------------------------------------------------ construir paginas
pages = []
pages.append(page_panel(1, with_title=True))
for n in (2, 3, 4, 5, 6):
    pages.append(page_panel(n))
pages.append(page_reflection())
pages.append(page_improvement())

script_blocks = [(f"PANEL {n} - " + ("BEGINNING" if n <= 2 else ("DEVELOPMENT" if n <= 5 else "ENDING")), ORAL[n]) for n in range(1, 7)]
pages.append(text_page("ORAL SCRIPT", script_blocks, (255, 240, 200), (255, 210, 150), RED))

def page_vocab():
    page = halftone((W, H), (180, 220, 175), (225, 240, 215), step=20, r=5)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=12)
    m = 50
    label(d, m, m, "WORDS WE USED", GREEN, 44)

    # verbos irregulares
    top = m + 110
    d.rounded_rectangle([m, top, W - m, top + 330], radius=18, fill=PAPER, outline=INK, width=7)
    d.text((m + 30, top + 22), "IRREGULAR PAST VERBS", font=F(BANG, 36), fill=TEAL)
    verbs = ["have -> had", "make -> made", "see -> saw", "feel -> felt",
             "think -> thought", "come -> came", "lose -> lost", "learn -> learned"]
    f = F(ELITE, 30)
    for i, v in enumerate(verbs):
        col = i % 4
        row = i // 4
        d.text((m + 40 + col * ((W - 2 * m - 60) / 4), top + 92 + row * 80), v, font=f, fill=INK)

    # conectores
    top2 = top + 360
    d.rounded_rectangle([m, top2, W - m, top2 + 250], radius=18, fill=PAPER, outline=INK, width=7)
    d.text((m + 30, top2 + 22), "NARRATIVE CONNECTORS", font=F(BANG, 36), fill=PINK)
    conns = ["First", "Then", "Suddenly", "After that", "Later", "Finally"]
    fc = F(BANG, 46)
    for i, c in enumerate(conns):
        col = i % 3
        row = i // 3
        d.text((m + 40 + col * ((W - 2 * m - 60) / 3), top2 + 96 + row * 86), c, font=fc, fill=RED)

    # resumen de rubrica
    top3 = top2 + 280
    d.rounded_rectangle([m, top3, W - m, H - m], radius=18, fill=PAPER, outline=INK, width=7)
    d.text((m + 30, top3 + 22), "HOW OUR COMIC MEETS THE RUBRIC", font=F(BANG, 36), fill=GREEN)
    rows = [
        ("LANGUAGE USE 20%", "Past simple, irregular verbs and connectors in the six panels."),
        ("INTERACTION 25%", "Dialogue between teammates and with Mr. Olazaran, team roles and the improvement panel."),
        ("ORAL PRODUCTION 25%", "One oral script per panel, in the correct order."),
        ("COMIC 20%", "Six panels with narration box and speech bubbles, beginning, development and ending."),
        ("REFLECTION 10%", "What happened, why it was important, what I learned, feelings and consequence."),
    ]
    fr = F(BANG, 24)
    fb = F(ELITE, 24)
    y = top3 + 80
    for name, desc in rows:
        d.text((m + 40, y), name, font=fr, fill=BLUE)
        d.text((m + 430, y), desc, font=fb, fill=INK)
        y += 42

    d.text((m + 40, H - m - 60), "Thank you for reading our comic.", font=F(ELITE, 30), fill=INK)
    return page


pages.append(page_vocab())

first, rest = pages[0], pages[1:]
pdf = os.path.join(OUTDIR, "Historieta_Ingles_III_COMPLETO.pdf")
first.save(pdf, save_all=True, append_images=rest, resolution=200)
first.save("Historieta_Ingles_III_COMPLETO.pdf", save_all=True, append_images=rest, resolution=200)
print("PDF:", pdf, "paginas:", len(pages))
