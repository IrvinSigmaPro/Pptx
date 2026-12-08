#!/usr/bin/env python3
"""Agrega globitos de conversación a las viñetas, manteniendo la narración abajo."""
from PIL import Image, ImageDraw, ImageFont
import os

ASSETS = "_comic_smart_con_texto"  # ya tienen narración abajo
OUTDIR = "_comic_smart_dialogo"
os.makedirs(OUTDIR, exist_ok=True)

def get_font(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try:
        return ImageFont.truetype(p, size)
    except:
        return ImageFont.load_default()

# Diálogos por panel: (texto1, x1, y1, texto2, x2, y2) posiciones relativas
# Usamos coordenadas absolutas aproximadas según tamaño 1408x988
dialogues = {
    "panel1_texto.png": [
        ("We made a smart parking\nfor our school!", 60, 60),
        ("It looked great!", 950, 60),
    ],
    "panel2_texto.png": [
        ("First, we tried to\nfinish it!", 60, 60),
        ("We worked fast!", 950, 60),
    ],
    "panel3_texto.png": [
        ("Then, the screen\ndid not turn on!", 40, 50),
        ("I saw a bad\ncable!", 980, 50),
    ],
    "panel4_texto.png": [
        ("After that, the teacher\ncame and told us:\nhurry up!", 60, 50),
        ("We were working hard,\nteacher!", 1000, 60),
    ],
    "panel5_texto.png": [
        ("We fixed one error,\nbut another appeared!", 40, 50),
        ("We did not\ngive up!", 980, 50),
    ],
    "panel6_texto.png": [
        ("Finally, we finished\nit on time!", 60, 60),
        ("It worked! We felt\nso proud!", 950, 60),
    ],
}

def bubble_size(draw, text, font):
    lines = text.split("\n")
    max_w = max(draw.textlength(ln, font=font) for ln in lines)
    line_h = font.size + 8
    return max_w + 40, len(lines) * line_h + 30

def draw_bubble(draw, x, y, text, font):
    # medir texto
    lines = text.split("\n")
    max_w = max(draw.textlength(ln, font=font) for ln in lines)
    line_h = font.size + 8
    h = len(lines) * line_h + 30
    w = max_w + 40
    # caja blanca redondeada
    draw.rounded_rectangle([x, y, x+w, y+h], radius=25, fill="white", outline="black", width=4)
    # colita del globo (triángulo simple)
    # cola hacia abajo-centro
    tx = x + w//2
    ty = y + h
    draw.polygon([(tx-15, ty-2), (tx+15, ty-2), (tx, ty+35)], fill="white", outline="black")
    # tapar línea superior de la colita para que se vea integrada
    draw.line([(tx-15, ty-2), (tx+15, ty-2)], fill="white", width=4)
    # texto centrado
    ty2 = y + 15
    for ln in lines:
        tw = draw.textlength(ln, font=font)
        draw.text((x + (w-tw)//2, ty2), ln, fill="black", font=font)
        ty2 += line_h
    return w, h

for img_name, bubbles in dialogues.items():
    src = os.path.join(ASSETS, img_name)
    img = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(img)
    font = get_font(34, bold=True)
    for text, x, y in bubbles:
        bw, bh = bubble_size(d, text, font)
        W, H = img.size
        if y < 80:
            y = 80
        if x + bw > W - 15:
            x = max(15, W - 15 - bw)
        if y + bh + 40 > H - 20:
            y = max(15, H - 20 - bh - 40)
        draw_bubble(d, x, y, text, font)
    out = os.path.join(OUTDIR, img_name.replace("_texto.png", "_dialogo.png"))
    img.save(out)
    print(out)

print("listo")
