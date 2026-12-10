# -*- coding: utf-8 -*-
"""Vista previa aproximada del PPTX con PIL para control de calidad (no es render de PowerPoint)."""
import os, textwrap
from pptx import Presentation
from pptx.util import Emu
from PIL import Image, ImageDraw, ImageFont

PPTX = "Tarea_Huella_Hidrica_Carbono_y_Deforestacion_Papantla.pptx"
OUTDIR = "_preview_tarea"
os.makedirs(OUTDIR, exist_ok=True)
TTF = "/usr/share/fonts/truetype/dejavu/"
def font(sz, bold=False):
    return ImageFont.truetype(TTF + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), max(6, int(sz*96/72)))
def emu_in(v):
    return v/914400.0
def rgb_of(shape):
    try:
        f = shape.fill
        if f and f.fore_color and f.fore_color.rgb:
            c = f.fore_color.rgb
            return (c[0], c[1], c[2])
    except Exception:
        pass
    return None

prs = Presentation(PPTX)
W, H = int(prs.slide_width.inches*96), int(prs.slide_height.inches*96)
for idx, slide in enumerate(prs.slides, 1):
    img = Image.new("RGB", (W, H), (247,250,245))
    d = ImageDraw.Draw(img)
    for shp in slide.shapes:
        try:
            x, y, w, h = emu_in(shp.left), emu_in(shp.top), emu_in(shp.width), emu_in(shp.height)
        except Exception:
            continue
        # connector?
        if shp.shape_type is not None and str(shp.shape_type).endswith("LINE (9)") or "CONNECTOR" in str(type(shp)):
            try:
                d.line([x*96, y*96, (x+w)*96, (y+h)*96], fill=(180,190,180), width=2)
            except Exception:
                pass
            continue
        fill = rgb_of(shp)
        # line color
        try:
            lc = shp.line.color.rgb if shp.line and shp.line.color else None
            lc = (lc[0], lc[1], lc[2]) if lc else None
        except Exception:
            lc = None
        if fill:
            d.rounded_rectangle([x*96, y*96, (x+w)*96, (y+h)*96], radius=8, fill=fill, outline=lc, width=1)
        elif lc:
            d.rounded_rectangle([x*96, y*96, (x+w)*96, (y+h)*96], radius=8, outline=lc, width=1)
        # text
        if shp.has_text_frame:
            tf = shp.text_frame
            full = []
            for p in tf.paragraphs:
                t = "".join(r.text for r in p.runs)
                if t.strip():
                    full.append(t)
            if not full:
                continue
            # estimate font size from first run
            sz = 10
            try:
                sz = tf.paragraphs[0].runs[0].font.size.pt if tf.paragraphs[0].runs else 10
            except Exception:
                sz = 10
            f = font(sz)
            # wrap
            maxchars = max(8, int(w*96 / (sz*0.55)))
            lines = []
            for t in full:
                lines += textwrap.wrap(t, width=maxchars) or [""]
            ty = y*96 + 4
            for ln in lines[:12]:
                d.text((x*96+6, ty), ln, fill=(20,43,30), font=f)
                ty += sz*1.25
    img.save(os.path.join(OUTDIR, f"slide_{idx:02d}.jpg"), quality=80)
    print(f"slide {idx} ok")
print("preview en", OUTDIR)
