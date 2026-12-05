#!/usr/bin/env python3
"""Compose the six-panel comic "Delivery Number 47" into a single printable page."""

import math

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1600, 1990
M = 56
GUT = 20

PANEL_W = (W - 2 * M - GUT) // 2
PANEL_H = int(PANEL_W / 1.5)
TOP = 300

PAPER = (243, 236, 222)
INK = (24, 22, 26)
ACCENT = (224, 92, 44)
BUTTER = (250, 226, 150)
WHITE = (255, 253, 247)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bubble(base, x, y, text, w_max=300, size=27, tail=None, pad=20, fill=WHITE,
           radius=22, max_lines=4):
    """Speech bubble auto-sized to its text; top-left anchored at (x, y)."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fnt = font(size)
    while size > 12:
        fnt = font(size)
        lines = wrap(d, text, fnt, w_max - 2 * pad)
        if len(lines) <= max_lines:
            break
        size -= 1
    lines = wrap(d, text, fnt, w_max - 2 * pad)
    line_h = size * 1.24
    tw = max(d.textlength(l, font=fnt) for l in lines)
    bw = min(w_max, tw + 2 * pad)
    bh = len(lines) * line_h + 2 * pad
    box = (x, y, x + bw, y + bh)

    if tail:
        tx, ty = tail
        if ty < box[1]:                       # above
            ax = min(max(tx, box[0] + 34), box[2] - 34)
            pts = [(ax - 20, box[1] + 16), (ax + 20, box[1] + 16), (tx, ty)]
        elif ty > box[3]:                     # below
            ax = min(max(tx, box[0] + 34), box[2] - 34)
            pts = [(ax - 20, box[3] - 16), (ax + 20, box[3] - 16), (tx, ty)]
        elif tx < box[0]:                     # left
            ay = min(max(ty, box[1] + 30), box[3] - 30)
            pts = [(box[0] + 16, ay - 20), (box[0] + 16, ay + 20), (tx, ty)]
        else:                                 # right
            ay = min(max(ty, box[1] + 30), box[3] - 30)
            pts = [(box[2] - 16, ay - 20), (box[2] - 16, ay + 20), (tx, ty)]
        d.polygon(pts, fill=fill)
        d.line([pts[0], pts[2]], fill=INK, width=4)
        d.line([pts[1], pts[2]], fill=INK, width=4)

    d.rounded_rectangle(box, radius=radius, fill=fill, outline=INK, width=4)
    cy = box[1] + pad
    for line in lines:
        lw = d.textlength(line, font=fnt)
        d.text((box[0] + (bw - lw) / 2, cy), line, font=fnt, fill=INK)
        cy += line_h
    base.paste(layer, (0, 0), layer)
    return box


def caption(base, xy, text, w_max=320, size=23, pad=13):
    x, y = xy
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fnt = font(size)
    lines = wrap(d, text, fnt, w_max - 2 * pad)
    line_h = size * 1.24
    tw = max(d.textlength(l, font=fnt) for l in lines)
    bw = min(w_max, tw + 2 * pad)
    bh = len(lines) * line_h + 2 * pad
    box = (x, y, x + bw, y + bh)
    d.rectangle(box, fill=BUTTER, outline=INK, width=4)
    cy = y + pad
    for line in lines:
        d.text((x + (bw - d.textlength(line, font=fnt)) / 2, cy), line, font=fnt, fill=INK)
        cy += line_h
    base.paste(layer, (0, 0), layer)
    return box


def sfx(base, xy, text, size=72, angle=-11, max_w=None):
    """Draw outlined comic sound-effect lettering anchored at (x, y)."""
    fnt = font(size, True)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw, th = probe.textbbox((0, 0), text, font=fnt, stroke_width=8)[2:]
    if max_w:
        while tw + 40 > max_w and size > 20:
            size -= 2
            fnt = font(size, True)
            tw, th = probe.textbbox((0, 0), text, font=fnt, stroke_width=8)[2:]
    tmp = Image.new("RGBA", (int(tw) + 60, int(th) + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((30, 30), text, font=fnt, fill=(252, 214, 96),
           stroke_width=8, stroke_fill=INK)
    tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.paste(tmp, (int(xy[0]), int(xy[1])), tmp)


def badge(base, cx, cy, r_out=116, r_in=88, points=14, angle=-8):
    layer = Image.new("RGBA", (2 * r_out + 40, 2 * r_out + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = (r_out + 20, r_out + 20)
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    d.polygon(pts, fill=ACCENT, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=5, joint="curve")
    f1, f2 = font(34), font(30)
    d.text((c[0], c[1] - 20), "6", font=font(58), fill=INK, anchor="mm")
    d.text((c[0], c[1] + 32), "PANELS", font=f1, fill=INK, anchor="mm")
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)


def panel_image(box, path):
    im = Image.open(path).convert("RGB")
    tw, th = box[2] - box[0], box[3] - box[1]
    scale = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    im = im.crop(((im.width - tw) // 2, (im.height - th) // 2,
                  (im.width - tw) // 2 + tw, (im.height - th) // 2 + th))
    return im


def main():
    page = Image.new("RGBA", (W, H), PAPER + (255,))
    grain = Image.effect_noise((W, H), 16).convert("L").filter(ImageFilter.GaussianBlur(0.4))
    page = Image.composite(Image.new("RGBA", (W, H), (255, 255, 255, 26)), page,
                           grain.point(lambda v: 255 - v // 3))

    d = ImageDraw.Draw(page)

    # ---------------- masthead ----------------
    d.rectangle((M, 54, M + 14, 248), fill=ACCENT)
    d.text((M + 42, 60), "DELIVERY NUMBER 47", font=font(86), fill=INK)
    d.text((M + 46, 160), "A SHORT COMIC IN SIX PANELS  \u00b7  ENGLISH", font=font(26),
           fill=(92, 82, 86))
    d.text((M, 232), "Rain City, one minute before midnight.", font=font(24, False),
           fill=(104, 92, 96))
    badge(page, 1424, 158)

    # ---------------- panels ----------------
    cells = []
    for r in range(3):
        for c in range(2):
            x0 = M + c * (PANEL_W + GUT)
            y0 = TOP + r * (PANEL_H + GUT)
            cells.append((x0, y0, x0 + PANEL_W, y0 + PANEL_H))

    images = ["comic/panels/p1b.png", "comic/panels/p2.png", "comic/panels/p3.png",
              "comic/panels/p4.png", "comic/panels/p5.png", "comic/panels/p6b.png"]
    for box, path in zip(cells, images):
        page.paste(panel_image(box, path), (box[0], box[1]))
    d = ImageDraw.Draw(page)
    for box in cells:
        d.rectangle(box, outline=INK, width=5)

    def P(i, fx, fy):
        """Absolute point at fractional coords inside panel i."""
        b = cells[i]
        return (b[0] + fx * PANEL_W, b[1] + fy * PANEL_H)

    def C(i, fx, fy):
        b = cells[i]
        return (b[0] + fx * PANEL_W, b[1] + fy * PANEL_H)

    # 1 — the delivery run
    caption(page, C(0, 0.03, 0.815), "RAIN CITY. 11:58 PM.", w_max=330, size=23)
    bubble(page, *C(0, 0.50, 0.045), "Order 47. Two blocks. Easy.",
           w_max=340, size=27, tail=P(0, 0.50, 0.31))

    # 2 — the red light
    bubble(page, *C(1, 0.055, 0.035), "\u2014unless the route has kittens in it.",
           w_max=560, size=26, tail=P(1, 0.28, 0.34))
    caption(page, C(1, 0.04, 0.83), "IT DID.", w_max=150, size=23)

    # 3 — the box
    bubble(page, *C(2, 0.40, 0.035),
           "That's a wet box. That's a cold kitten. That's\u2026 a problem.",
           w_max=400, size=26, tail=P(2, 0.43, 0.30))
    bubble(page, *C(2, 0.60, 0.735), "mew.", w_max=140, size=25, tail=P(2, 0.70, 0.62))

    # 4 — the splash
    sfx(page, (cells[3][0] + 26, cells[3][1] + PANEL_H - 168), "FWOOOSH!", size=58,
        max_w=PANEL_W - 60)
    bubble(page, *C(3, 0.42, 0.035), "Cargo secured. Cargo is purring.",
           w_max=400, size=25, tail=P(3, 0.53, 0.30))

    # 5 — the door
    bubble(page, *C(4, 0.025, 0.03), "You're late.", w_max=290, size=28,
           tail=P(4, 0.49, 0.10))
    bubble(page, *C(4, 0.40, 0.735), "Pizza's cold. Passenger's warm.",
           w_max=400, size=23, tail=P(4, 0.315, 0.80))

    # 6 — inside
    bubble(page, *C(5, 0.43, 0.025), "Next delivery: a bed.", w_max=330, size=24,
           tail=P(5, 0.58, 0.33))
    c1 = caption(page, C(5, 0.025, 0.765), "Order 47, delivered cold.",
                 w_max=340, size=21)
    caption(page, (c1[0], c1[3] + 12), "RATED: \u2605\u2605\u2605\u2605\u2605",
            w_max=300, size=21)

    # ---------------- footer ----------------
    fy = TOP + 3 * PANEL_H + 2 * GUT + 28
    d.line((M, fy, W - M, fy), fill=(146, 134, 128), width=3)
    d.text((M, fy + 16), "THE END", font=font(30), fill=INK)
    d.text((W - M, fy + 20), "Story, panel art and lettering made for you  \u00b7  2026",
           font=font(21, False), fill=(112, 102, 106), anchor="ra")
    d.text((W - M, fy + 52), "Delivery Number 47  \u00b7  six panels  \u00b7  English",
           font=font(19, False), fill=(142, 130, 132), anchor="ra")

    out = page.convert("RGB")
    out.save("comic/Delivery-Number-47.png", optimize=True)
    out.save("comic/Delivery-Number-47.jpg", quality=92, optimize=True)
    print("saved", out.size)


if __name__ == "__main__":
    main()
