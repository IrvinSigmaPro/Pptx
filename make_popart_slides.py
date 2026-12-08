#!/usr/bin/env python3
"""Diapositivas de contenido (reflexión, retroalimentación, rúbrica, vocabulario)
en el mismo lenguaje pop-art. El TEXTO es idéntico al de la versión FINAL."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = "_comic_popart"
FDIR = "fonts"
INK = (26, 24, 30)
YELLOW = (255, 214, 51)
RED = (230, 57, 70)
TEAL = (29, 161, 165)
PINK = (255, 92, 138)
PAPER = (255, 252, 244)
CREAM = (255, 245, 219)
GREEN = (58, 125, 68)
BLUE = (43, 108, 176)


def F(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


BANGERS = "Bangers-Regular.ttf"
LUCKY = "LuckiestGuy-Regular.ttf"
ELITE = "SpecialElite-Regular.ttf"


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


def header(img, title, accent=YELLOW):
    d = ImageDraw.Draw(img)
    W = img.width
    d.rounded_rectangle([60, 40, 260, 118], radius=12, fill=accent, outline=INK, width=6)
    d.text((86, 52), "INGLES III", font=F(BANGERS, 40), fill=INK)
    d.rounded_rectangle([282, 40, 620, 118], radius=12, fill=INK)
    d.text((306, 52), "WWWS-00", font=F(BANGERS, 40), fill=YELLOW)
    f = F(LUCKY, 70)
    d.text((60, 140), title, font=f, fill=PAPER, stroke_width=9, stroke_fill=INK)
    return 230


def card(img, box, fill=PAPER, radius=26, s=12):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([box[0] + s, box[1] + s, box[2] + s, box[3] + s], radius=radius, fill=(120, 110, 100))
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=INK, width=8)


def tag(img, x, y, text, color=RED, fs=44, txtcol=PAPER):
    d = ImageDraw.Draw(img)
    f = F(BANGERS, fs)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 56, y + fs + 26], radius=10, fill=color, outline=INK, width=6)
    d.text((x + 28, y + 10), text, font=f, fill=txtcol)
    return tw + 56


def body(img, x, y, lines, fsize=33, color=INK, lh=None, font=ELITE, max_w=None):
    d = ImageDraw.Draw(img)
    f = F(font, fsize)
    lh = lh or int(fsize * 1.32)
    for ln in lines:
        for sub in (wrap(d, ln, f, max_w) if max_w else [ln]):
            d.text((x, y), sub, font=f, fill=color)
            y += lh
    return y


# ------------------------------------------------------------ REFLEXIÓN
def slide_reflection():
    W, H = 2000, 1125
    img = halftone((W, H), (255, 255, 255), TEAL, step=22, r=5)
    y = header(img, "MY REFLECTION")
    card(img, (60, y, 1940, 1060))
    d = ImageDraw.Draw(img)
    d.text((110, y + 30), "What happened, why it was important, and what I learned",
           font=F(BANGERS, 46), fill=RED)

    items = [
        ("WHAT HAPPENED", "The screen did not turn on because of an error in the wiring. We fixed it ten minutes before the exhibition and we presented our smart parking.", YELLOW),
        ("WHY IT WAS IMPORTANT", "We learned to work under pressure and to check our work carefully, with time against us.", PINK),
        ("WHAT I LEARNED", "When we have a problem, we can fix it if we work together, we stay calm, and we do not give up.", (150, 220, 150)),
        ("HOW I FELT", "At first I felt nervous and worried. In the middle I felt stressed. At the end I felt proud and happy.", (150, 200, 240)),
        ("CONSEQUENCE", "Our project worked very well and many people saw it. I will never forget this day.", (255, 200, 120)),
    ]
    yy = y + 118
    for name, text, col in items:
        d.rounded_rectangle([110, yy, 1890, yy + 128], radius=16, fill=col, outline=INK, width=6)
        d.text((138, yy + 42), name, font=F(BANGERS, 40), fill=INK)
        lines = wrap(d, text, F(ELITE, 31), 1230)
        ty = yy + 26 if len(lines) > 1 else yy + 46
        for ln in lines[:3]:
            d.text((580, ty), ln, font=F(ELITE, 31), fill=INK)
            ty += 38
        yy += 142
    out = os.path.join(OUT, "slide_reflection.png")
    img.save(out)
    print(out)


# ------------------------------------------------------------ RETROALIMENTACIÓN
def slide_feedback():
    W, H = 2000, 1125
    img = halftone((W, H), (255, 255, 255), RED, step=22, r=5)
    y = header(img, "FEEDBACK WE RECEIVED")
    card(img, (60, y, 990, 800), fill=PAPER)
    d = ImageDraw.Draw(img)
    tag(img, 100, y + 30, "FIRST VERSION", RED, 42)
    body(img, 110, y + 110, [
        "We repeated 'and' many times",
        "We forgot connectors",
        "Some past verbs were wrong",
        "The story was not in order",
    ], 31, max_w=820)

    card(img, (1010, y, 1940, 800), fill=(226, 246, 220))
    tag(img, 1050, y + 30, "FINAL VERSION", GREEN, 42)
    body(img, 1060, y + 110, [
        "We added: First, Then, After that, Later, Finally",
        "We corrected: had, made, saw, felt, came, won",
        "We organized: Beginning -> Development -> Ending",
        "We practiced the oral narration",
    ], 31, max_w=820)

    card(img, (60, 830, 1940, 1060), fill=CREAM)
    d = ImageDraw.Draw(img)
    tag(img, 100, 858, "TEAM ROLES", BLUE, 40)
    body(img, 110, 930, [
        "[Nombre 1] drew panels 1-2  •  [Nombre 2] wrote the text  •  [Nombre 3] presented and checked verbs.",
        "We listened to each other and we corrected errors together.",
    ], 30, max_w=1770)
    out = os.path.join(OUT, "slide_feedback.png")
    img.save(out)
    print(out)


# ------------------------------------------------------------ RÚBRICA
def slide_rubric():
    W, H = 2000, 1125
    img = halftone((W, H), (255, 255, 255), BLUE, step=22, r=5)
    y = header(img, "HOW OUR COMIC MEETS THE RUBRIC")
    card(img, (60, y, 1940, 1060))
    d = ImageDraw.Draw(img)
    rows = [
        ("LANGUAGE USE 20%", "Past simple + irregular verbs (had, made, saw, came, told, felt, did not give up) + connectors (First, Then, After that, Later, Finally)", YELLOW),
        ("INTERACTION 25%", "Team dialogue panels 1-6, teacher-student talk in panel 4, feedback slide, team roles", PINK),
        ("ORAL PRODUCTION 25%", "One oral script per panel in the speaker notes; clear sequence and connectors", (150, 220, 150)),
        ("COMIC 20%", "6 numbered panels, narration box + speech bubbles, beginning / development / ending", (150, 200, 240)),
        ("REFLECTION 10%", "Slide 8: what happened, why it was important, what I learned, emotions, consequence", (255, 200, 120)),
    ]
    yy = y + 45
    for name, text, col in rows:
        d.rounded_rectangle([100, yy, 1900, yy + 140], radius=16, fill=col, outline=INK, width=6)
        d.text((130, yy + 45), name, font=F(BANGERS, 34), fill=INK)
        lines = wrap(d, text, F(ELITE, 26), 1040)
        ty = yy + 26
        for ln in lines[:3]:
            d.text((700, ty), ln, font=F(ELITE, 26), fill=INK)
            ty += 34
        yy += 156
    out = os.path.join(OUT, "slide_rubric.png")
    img.save(out)
    print(out)


# ------------------------------------------------------------ VOCABULARIO
def slide_vocab():
    W, H = 2000, 1125
    img = halftone((W, H), (255, 255, 255), GREEN, step=22, r=5)
    y = header(img, "WORDS WE USED")
    card(img, (60, y, 990, 760))
    d = ImageDraw.Draw(img)
    tag(img, 100, y + 30, "IRREGULAR PAST VERBS", TEAL, 40)
    verbs = ["have -> had", "make -> made", "see -> saw", "feel -> felt",
             "think -> thought", "come -> came", "lose -> lost", "learn -> learned"]
    yy = y + 108
    for i, v in enumerate(verbs):
        col = i % 2
        row = i // 2
        d.text((120 + col * 420, yy + row * 58), v, font=F(ELITE, 30), fill=INK)

    card(img, (1010, y, 1940, 760))
    tag(img, 1050, y + 30, "NARRATIVE CONNECTORS", PINK, 40)
    conns = ["First", "Then", "Suddenly", "After that", "Later", "Finally"]
    yy = y + 108
    for i, c in enumerate(conns):
        col = i % 2
        row = i // 2
        d.text((1070 + col * 430, yy + row * 58), c, font=F(BANGERS, 44), fill=RED)

    card(img, (60, 790, 1940, 1060), fill=CREAM)
    d = ImageDraw.Draw(img)
    body(img, 110, 830, [
        "This comic tells a real school experience with beginning, development and ending,",
        "in past simple, with connectors and teamwork. Thank you!",
    ], 34, max_w=1770)
    out = os.path.join(OUT, "slide_vocab.png")
    img.save(out)
    print(out)


slide_reflection()
slide_feedback()
slide_rubric()
slide_vocab()
print("listo slides")
