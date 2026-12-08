#!/usr/bin/env python3
"""
PDFs finales con las vinetas AGRUPADAS (formato largo, cada vineta a todo lo ancho):

  A) "2 hojas": Hoja 1 = titulo + vinetas 1-3. Hoja 2 = vinetas 4-6 + reflexion
     + como mejoramos + equipo. Luego el guion oral y el vocabulario.
  B) "1 hoja":  Hoja 1 = titulo + las 6 vinetas + reflexion. Luego como mejoramos
     + equipo, guion oral y vocabulario.

Reutiliza los generadores de make_clean_sheets.py.
"""
import importlib.util, sys
from PIL import Image

spec = importlib.util.spec_from_file_location("mcs", "make_clean_sheets.py")
mcs = importlib.util.module_from_spec(spec)
sys.modules["mcs"] = mcs
spec.loader.exec_module(mcs)   # genera las hojas largas

W = 2500
ELITE = mcs.ELITE
BANG = mcs.BANGERS
INK = mcs.INK
PAPER = mcs.PAPER


def text_sheet(title, blocks, bg, dot, labelcol, W=2500):
    """Hoja larga de texto con el mismo lenguaje visual."""
    from PIL import ImageDraw, ImageFont
    Fh = mcs.F(BANG, 92)
    fb = mcs.F(ELITE, 52)

    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    pad = 90
    y = pad + 150
    prepared = []
    for head, body in blocks:
        lines = mcs.wrap(tmp, body, fb, W - 2 * pad - 40)
        prepared.append((head, lines))
        y += 96 + len(lines) * 70 + 46
    H = y + pad

    page = mcs.halftone((W, H), dot, bg, step=20, r=5)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=14)

    # etiqueta titulo
    tw = d.textlength(title, font=Fh)
    d.rounded_rectangle([pad, pad, pad + tw + 80, pad + 130], radius=18, fill=labelcol, outline=INK, width=8)
    d.text((pad + 40, pad + 16), title, font=Fh, fill=PAPER)

    # tarjeta
    d.rounded_rectangle([pad, pad + 165, W - pad, H - pad], radius=26, fill=PAPER, outline=INK, width=10)

    yy = pad + 230
    fh = mcs.F(BANG, 64)
    for head, lines in prepared:
        d.text((pad + 50, yy), head, font=fh, fill=labelcol)
        yy += 90
        for ln in lines:
            d.text((pad + 56, yy), ln, font=fb, fill=INK)
            yy += 70
        yy += 46
    return page


# ---------------- paginas de apoyo ----------------
FONTS = None
# guion oral
script_blocks = []
ORAL = {
 1: "Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited.",
 2: "On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning. We worked fast, but it was not enough.",
 3: "Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring.",
 4: "After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous because we had very little time.",
 5: "Later, we hurried to finish, but when we fixed one fault, another one appeared. But we worked together and we did not give up.",
 6: "Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy. It was the best day!",
}
for n in range(1, 7):
    stage = "BEGINNING" if n <= 2 else ("DEVELOPMENT" if n <= 5 else "ENDING")
    script_blocks.append((f"PANEL {n} - {stage}", ORAL[n]))

script_page = text_sheet("ORAL SCRIPT", script_blocks, (255, 240, 200), (255, 210, 150), mcs.RED, W=W)

vocab_blocks = [
 ("IRREGULAR PAST VERBS", "have -> had     make -> made     see -> saw     feel -> felt     think -> thought     come -> came     lose -> lost     learn -> learned"),
 ("NARRATIVE CONNECTORS", "First     Then     Suddenly     After that     Later     Finally"),
 ("LANGUAGE USE 20%", "Past simple, irregular verbs and connectors in the six panels."),
 ("INTERACTION 25%", "Dialogue between teammates and with Mr. Olazaran, team roles and the improvement panel."),
 ("ORAL PRODUCTION 25%", "One oral script per panel, in the correct order."),
 ("COMIC 20%", "Six panels with narration box and speech bubbles, beginning, development and ending."),
 ("REFLECTION 10%", "What happened, why it was important, what I learned, feelings and consequence."),
 ("THE END", "Thank you for reading our comic."),
]
vocab_page = text_sheet("WORDS WE USED + RUBRIC", vocab_blocks, (225, 240, 215), (180, 220, 175), (58, 125, 68), W=W)

# ---------------- PDF A: 2 hojas de vinetas ----------------
h1 = Image.open("_comic_clean/hoja1_1-3_grande.png").convert("RGB")
h2 = Image.open("_comic_clean/hoja2_4-6_grande.png").convert("RGB")
a_pages = [h1, h2, script_page, vocab_page]
a_pages[0].save("Historieta_2hojas_Vinetas_3xHoja.pdf", save_all=True, append_images=a_pages[1:], resolution=200)
print("2 hojas ->", len(a_pages), "paginas", [p.size for p in a_pages])

# ---------------- PDF B: las 6 en una hoja ----------------
h6 = Image.open("_comic_clean/hoja_6_grande.png").convert("RGB")
# el panel de mejora + equipo va aparte para que la hoja 1 no quede altisima
improve = mcs.improvement_panel(W)
team = mcs.credits_panel(W)
extra = mcs.stack_items([improve, team], W, gap=40)
b_pages = [h6, extra, script_page, vocab_page]
b_pages[0].save("Historieta_1hoja_Vinetas_6.pdf", save_all=True, append_images=b_pages[1:], resolution=200)
print("1 hoja ->", len(b_pages), "paginas", [p.size for p in b_pages])
