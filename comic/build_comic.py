#!/usr/bin/env python3
"""Compose the six-panel comic "Delivery Number 47" — risograph zine edition."""

import math
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageStat

W, H = 1600, 2000
M = 54
GUT = 22

PANEL_W = (W - 2 * M - GUT) // 2
PANEL_H = int(PANEL_W / 1.5)
TOP = 300

INK = (28, 25, 24)
ACCENT = (216, 88, 46)
BUTTER = (250, 226, 158)
WHITE = (252, 245, 228)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PANELS = ["comic/panels/p1.png", "comic/panels/p2.png", "comic/panels/p3.png",
          "comic/panels/p4.png", "comic/panels/p5.png", "comic/panels/p6.png"]


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


# ---------------------------------------------------------------- hand-drawn primitives
def wobble_rect(draw, box, seed=0, amp=1.8, r=16, fill=None, outline=INK,
                width=3, samples=14):
    """Rounded rectangle drawn as a slightly shaky, hand-inked path."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    r = min(r, (x1 - x0) / 2 - 1, (y1 - y0) / 2 - 1)
    pts = []
    corners = [(x1 - r, y0 + r, -90, 0), (x1 - r, y1 - r, 0, 90),
               (x0 + r, y1 - r, 90, 180), (x0 + r, y0 + r, 180, 270)]
    for cx, cy, a0, a1 in corners:
        for i in range(5):
            a = math.radians(a0 + (a1 - a0) * i / 4)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    # sample the straight edges so the jitter reads along their length
    def edge(p, q):
        n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) // 26))
        return [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n)
                for i in range(1, n)]
    core = [pts[0]]
    for i in range(1, len(pts)):
        core += edge(pts[i - 1], pts[i])
        core.append(pts[i])
    core += edge(core[-1], core[0])
    jit = [(x + rnd.uniform(-amp, amp), y + rnd.uniform(-amp, amp)) for x, y in core]
    if fill:
        draw.polygon(jit, fill=fill)
    draw.line(jit + [jit[0]], fill=outline, width=width, joint="curve")
    # second, lighter pass for the sketchy double-stroke look
    jit2 = [(x + rnd.uniform(-amp * .8, amp * .8), y + rnd.uniform(-amp * .8, amp * .8))
            for x, y in core]
    draw.line(jit2 + [jit2[0]], fill=outline, width=max(1, width - 2), joint="curve")


def hand_text(layer, xy, text, size, fill=INK, angle=-0.6, anchor="lt", bold=True):
    """Text drawn with a small, human-looking tilt."""
    fnt = font(size, bold)
    d0 = ImageDraw.Draw(layer)
    bx = d0.textbbox((0, 0), text, font=fnt)
    pad = 12
    tmp = Image.new("RGBA", (bx[2] + 2 * pad, bx[3] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((pad - bx[0], pad - bx[1]), text, font=fnt, fill=fill)
    tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    if anchor == "lt":
        pos = (xy[0], xy[1])
    elif anchor == "rt":                    # right-aligned to xy
        pos = (xy[0] - tmp.width, xy[1])
    else:                                   # centred on xy
        pos = (xy[0] - tmp.width / 2, xy[1] - tmp.height / 2)
    layer.paste(tmp, (int(pos[0]), int(pos[1])), tmp)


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


def bubble(base, xy, text, w_max=300, size=26, tail=None, pad=20, max_lines=4, seed=1):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    while size > 12:
        fnt = font(size)
        lines = wrap(d, text, fnt, w_max - 2 * pad)
        if len(lines) <= max_lines:
            break
        size -= 1
    fnt = font(size)
    lines = wrap(d, text, fnt, w_max - 2 * pad)
    line_h = size * 1.26
    bw = min(w_max, max(d.textlength(l, font=fnt) for l in lines) + 2 * pad)
    bh = len(lines) * line_h + 2 * pad
    box = (xy[0], xy[1], xy[0] + bw, xy[1] + bh)

    if tail:
        tx, ty = tail
        if ty < box[1]:
            ax = min(max(tx, box[0] + 34), box[2] - 34)
            pts = [(ax - 18, box[1] + 14), (ax + 18, box[1] + 14), (tx, ty)]
        elif ty > box[3]:
            ax = min(max(tx, box[0] + 34), box[2] - 34)
            pts = [(ax - 18, box[3] - 14), (ax + 18, box[3] - 14), (tx, ty)]
        elif tx < box[0]:
            ay = min(max(ty, box[1] + 30), box[3] - 30)
            pts = [(box[0] + 14, ay - 18), (box[0] + 14, ay + 18), (tx, ty)]
        else:
            ay = min(max(ty, box[1] + 30), box[3] - 30)
            pts = [(box[2] - 14, ay - 18), (box[2] - 14, ay + 18), (tx, ty)]
        d.polygon(pts, fill=WHITE)
        d.line([pts[0], pts[2]], fill=INK, width=3)
        d.line([pts[1], pts[2]], fill=INK, width=3)

    wobble_rect(d, box, seed=seed, amp=1.6, r=18, fill=WHITE, width=3)
    rnd = random.Random(seed + 99)
    cy = box[1] + pad
    for line in lines:
        lw = d.textlength(line, font=fnt)
        hand_text(layer, (box[0] + (bw - lw) / 2 + rnd.uniform(-1.5, 1.5),
                          cy + rnd.uniform(-0.8, 0.8)),
                  line, size, angle=rnd.uniform(-0.8, 0.8))
        cy += line_h
    base.paste(layer, (0, 0), layer)
    return box


def caption(base, xy, text, w_max=320, size=22, pad=13, seed=7):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fnt = font(size)
    lines = wrap(d, text, fnt, w_max - 2 * pad)
    line_h = size * 1.26
    bw = min(w_max, max(d.textlength(l, font=fnt) for l in lines) + 2 * pad)
    bh = len(lines) * line_h + 2 * pad
    box = (xy[0], xy[1], xy[0] + bw, xy[1] + bh)
    wobble_rect(d, box, seed=seed, amp=1.4, r=6, fill=BUTTER, width=3)
    cy = box[1] + pad
    rnd = random.Random(seed + 5)
    for line in lines:
        lw = d.textlength(line, font=fnt)
        hand_text(layer, (box[0] + (bw - lw) / 2 + rnd.uniform(-1.2, 1.2), cy),
                  line, size, angle=rnd.uniform(-0.7, 0.7))
        cy += line_h
    base.paste(layer, (0, 0), layer)
    return box


def sfx(base, xy, text, size=70, angle=-9, max_w=None):
    fnt = font(size, True)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw, th = probe.textbbox((0, 0), text, font=fnt, stroke_width=8)[2:]
    while max_w and tw + 40 > max_w and size > 20:
        size -= 2
        fnt = font(size, True)
        tw, th = probe.textbbox((0, 0), text, font=fnt, stroke_width=8)[2:]
    tmp = Image.new("RGBA", (int(tw) + 60, int(th) + 60), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((30, 30), text, font=fnt, fill=(250, 208, 96),
                             stroke_width=8, stroke_fill=INK)
    tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.paste(tmp, (int(xy[0]), int(xy[1])), tmp)


def starburst(layer, cx, cy, r_out=112, r_in=84, points=13, angle=-7):
    tmp = Image.new("RGBA", (2 * r_out + 50, 2 * r_out + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    c = (r_out + 25, r_out + 25)
    pts = []
    for i in range(points * 2):
        r = (r_out if i % 2 == 0 else r_in) + random.uniform(-4, 4)
        a = math.pi * i / points
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    d.polygon(pts, fill=ACCENT)
    d.line(pts + [pts[0]], fill=INK, width=4, joint="curve")
    hand_text(tmp, c, "6", 56, angle=angle / 2, anchor="center")
    hand_text(tmp, (c[0], c[1] + 42), "PANELS", 26, angle=angle / 2, anchor="center")
    tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    layer.paste(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)), tmp)


# ---------------------------------------------------------------- page
def main():
    first = Image.open(PANELS[0]).convert("RGB")
    edge = ImageStat.Stat(first.crop((0, 0, first.width, 8))).median
    paper = tuple(min(250, int(v * 0.72 + 255 * 0.28)) for v in edge)
    page = Image.new("RGBA", (W, H), paper + (255,))
    grain = Image.effect_noise((W, H), 26).convert("L").filter(ImageFilter.GaussianBlur(0.5))
    page = Image.composite(Image.new("RGBA", (W, H), (255, 252, 240, 34)), page,
                           grain.point(lambda v: 255 - v // 4))

    d = ImageDraw.Draw(page)

    # masthead ------------------------------------------------------------
    d.rectangle((M, 62, M + 12, 250), fill=ACCENT)
    hand_text(page, (M + 40, 58), "DELIVERY NUMBER 47", 84, angle=-0.5)
    hand_text(page, (M + 46, 168), "A SIX-PANEL COMIC  \u00b7  ENGLISH", 24,
              fill=(108, 92, 86), angle=-0.4)
    hand_text(page, (M + 2, 232), "Rain City, one minute before midnight.", 22,
              fill=(112, 96, 90), angle=-0.3, bold=False)
    # inked rule under the masthead
    rule = [(M + i, 282 + math.sin(i / 42) * 1.6 + random.uniform(-1, 1))
            for i in range(0, 700, 6)]
    d.line(rule, fill=INK, width=4, joint="curve")
    starburst(page, 1425, 158)

    # panels -------------------------------------------------------------
    cells = []
    for r in range(3):
        for c in range(2):
            x0 = M + c * (PANEL_W + GUT)
            y0 = TOP + r * (PANEL_H + GUT)
            cells.append((x0, y0, x0 + PANEL_W, y0 + PANEL_H))

    for i, (box, path) in enumerate(zip(cells, PANELS)):
        im = Image.open(path).convert("RGB")
        tw, th = box[2] - box[0], box[3] - box[1]
        sc = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
        im = im.crop(((im.width - tw) // 2, (im.height - th) // 2,
                      (im.width - tw) // 2 + tw, (im.height - th) // 2 + th))
        page.paste(im, (box[0], box[1]))
    d = ImageDraw.Draw(page)
    for i, box in enumerate(cells):
        wobble_rect(d, box, seed=40 + i, amp=1.7, r=3, width=4)

    def P(i, fx, fy):
        b = cells[i]
        return (b[0] + fx * PANEL_W, b[1] + fy * PANEL_H)

    # 1 — the run
    caption(page, P(0, 0.03, 0.80), "RAIN CITY. 11:58 PM.", w_max=330, size=22, seed=11)
    bubble(page, P(0, 0.49, 0.05), "Order 47. Two blocks. Easy.",
           w_max=340, size=26, tail=P(0, 0.46, 0.30), seed=12)

    # 2 — the red light
    bubble(page, P(1, 0.30, 0.04), "\u2014unless the route has kittens in it.",
           w_max=500, size=25, tail=P(1, 0.28, 0.42), seed=21)
    caption(page, P(1, 0.03, 0.83), "IT DID.", w_max=170, size=22, seed=22)

    # 3 — the box
    bubble(page, P(2, 0.36, 0.03),
           "That's a wet box. That's a cold kitten. That's\u2026 a problem.",
           w_max=420, size=25, tail=P(2, 0.38, 0.28), seed=31)
    bubble(page, P(2, 0.55, 0.79), "mew.", w_max=150, size=24,
           tail=P(2, 0.65, 0.68), seed=32)

    # 4 — the splash
    sfx(page, (cells[3][0] + 22, cells[3][1] + PANEL_H - 210), "FWOOOSH!",
        size=56, max_w=PANEL_W - 70)
    bubble(page, P(3, 0.40, 0.035), "Cargo secured. Cargo is purring.",
           w_max=400, size=24, tail=P(3, 0.52, 0.24), seed=41)

    # 5 — the door
    bubble(page, P(4, 0.025, 0.035), "You're late.", w_max=280, size=27,
           tail=P(4, 0.52, 0.17), seed=51)
    bubble(page, P(4, 0.29, 0.755), "Pizza's cold. Passenger's warm.",
           w_max=340, size=22, tail=P(4, 0.29, 0.63), seed=52)

    # 6 — inside
    bubble(page, P(5, 0.40, 0.035), "Next delivery: a bed.", w_max=330, size=23,
           tail=P(5, 0.58, 0.30), seed=61)
    c1 = caption(page, P(5, 0.025, 0.775), "Order 47, delivered cold.",
                 w_max=330, size=21, seed=62)
    caption(page, (c1[0], c1[3] + 12), "RATED: \u2605\u2605\u2605\u2605\u2605",
            w_max=290, size=21, seed=63)

    # colophon -----------------------------------------------------------
    fy = TOP + 3 * PANEL_H + 2 * GUT + 30
    rule2 = [(M + i, fy + math.sin(i / 55) * 1.4 + random.uniform(-1, 1))
             for i in range(0, W - 2 * M, 6)]
    d.line(rule2, fill=INK, width=3, joint="curve")
    hand_text(page, (M, fy + 14), "THE END", 28, angle=-0.4)
    hand_text(page, (W - M, fy + 22),
              "Story, panels and lettering made for you  \u00b7  2026", 20,
              fill=(120, 104, 98), angle=-0.2, anchor="rt")
    hand_text(page, (W - M, fy + 54),
              "Delivery Number 47  \u00b7  risograph edition  \u00b7  six panels", 18,
              fill=(140, 122, 116), angle=-0.2, anchor="rt")

    out = page.convert("RGB")
    out.save("comic/Delivery-Number-47.png", optimize=True)
    out.save("comic/Delivery-Number-47.jpg", quality=92, optimize=True)
    out.save("comic/Delivery-Number-47.pdf", resolution=200.0)
    print("saved", out.size, "paper", paper)


if __name__ == "__main__":
    main()
