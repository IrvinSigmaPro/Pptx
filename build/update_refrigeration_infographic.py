"""Retheme the existing cooling infographic page without changing its template.
Replaces only the embedded river photos, recolors existing panels/text, and keeps
all card geometry, page order, and text placement intact.
"""
from pathlib import Path
from io import BytesIO
import os
import fitz
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'Demanda_Energetica_Refrigeracion_Compilado.pdf'
# Downloaded source photos: Pexels / alpha innotec (free stock photo), and ABC News / Ursula Malone.
# https://www.pexels.com/photo/minimalist-outdoor-air-conditioner-unit-against-blue-sky-39318564/
# https://www.abc.net.au/news/2021-08-24/nsw-green-roofs-make-solar-panels-more-efficient/100400552
HERO=ROOT/'build/cooling_ac_pexels.jpg'
ROOFTOP=ROOT/'build/green_roof_abc.jpg'

# Palette for refrigeration / energy: cool blues, ice cyan, and a restrained teal.
BLUE_DARK=(22/255,74/255,101/255)
BLUE_MID=(43/255,121/255,148/255)
TEXT_DARK=(37/255,57/255,72/255)
MUTED=(99/255,128/255,143/255)


def recolor_value(color):
    mapping={
        0x315E36:BLUE_DARK,
        0x557F50:BLUE_MID,
        0x303D31:TEXT_DARK,
        0x71836B:MUTED,
    }
    return mapping.get(color,((color>>16&255)/255,(color>>8&255)/255,(color&255)/255))


def capture_lines(page):
    out=[]
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block: continue
        for line in block['lines']:
            spans=[s for s in line['spans'] if s['text'].strip()]
            if spans:
                out.append({'spans':spans,'text':''.join(s['text'] for s in spans).strip(),
                            'bbox':fitz.Rect(line['bbox'])})
    return out


def clear_text_only(page, lines):
    for line in lines:
        for span in line['spans']:
            page.add_redact_annot(fitz.Rect(span['bbox']),fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)


def recolor_drawing(page,drawing,fill,color):
    """Replay an existing vector path with new colors, preserving its geometry."""
    sh=page.new_shape()
    for item in drawing['items']:
        kind=item[0]
        if kind=='l': sh.draw_line(item[1],item[2])
        elif kind=='c': sh.draw_bezier(item[1],item[2],item[3],item[4])
        elif kind=='re': sh.draw_rect(item[1])
        elif kind=='qu': sh.draw_quad(item[1])
    sh.finish(width=drawing['width'] or 0,
              color=color,
              fill=fill,
              closePath=drawing['type']!='s')
    sh.commit(overlay=True)


def retint_background(image_bytes):
    im=Image.open(BytesIO(image_bytes)).convert('RGB')
    gray=ImageOps.grayscale(im)
    # A low-contrast icy-blue wash keeps the original template artwork faintly visible.
    cool=ImageOps.colorize(gray,black='#B6D0DB',white='#F3F8FA')
    return cool


def crop_assets(hero_path,rooftop_path):
    hero=Image.open(hero_path).convert('RGB')
    w,h=hero.size
    target_h=int(w/3.0)
    # Center the crop on the HVAC unit so it remains recognizable in the wide banner.
    top=max(0,(h-target_h)//2)
    hero=hero.crop((0,top,w,min(h,top+target_h)))
    hero=hero.resize((1200,400),Image.Resampling.LANCZOS)
    hero_file=ROOT/'build/.cooling_hero_crop.jpg'
    hero.save(hero_file,quality=92,optimize=True)

    roof=Image.open(rooftop_path).convert('RGB')
    w,h=roof.size
    target_w=int(h*(201.6/147.2))
    left=max(0,(w-target_w)//2)
    roof=roof.crop((left,0,left+target_w,h)).resize((1000,731),Image.Resampling.LANCZOS)
    roof_file=ROOT/'build/.cooling_rooftop_crop.jpg'
    roof.save(roof_file,quality=92,optimize=True)
    return hero_file,roof_file


def recolor_shapes(page):
    ds=page.get_drawings()
    # Existing page-2 geometry: main card field, header pill, seven info cards,
    # three indicator-ring pairs, then the source footer.
    if len(ds)<16: raise ValueError('The supplied infographic template paths were not found.')
    # Keep the large translucent base panel in its original position so that
    # the new cooling photos remain visible through the template's open area.
    # Its mint tint already reads as a cool, energy-saving palette.
    recolor_drawing(page,ds[1],fill=(33/255,104/255,135/255),color=None)
    card_fill=(245/255,250/255,252/255)
    card_edge=(190/255,216/255,228/255)
    for idx in range(2,9):
        recolor_drawing(page,ds[idx],fill=card_fill,color=card_edge)
    ring_colors=[(213/255,231/255,238/255),(37/255,126/255,157/255),
                 (213/255,231/255,238/255),(75/255,157/255,181/255),
                 (213/255,231/255,238/255),(45/255,106/255,139/255)]
    for idx,col in zip(range(9,15),ring_colors):
        recolor_drawing(page,ds[idx],fill=None,color=col)
    recolor_drawing(page,ds[15],fill=(238/255,246/255,249/255),
                    color=(215/255,232/255,239/255))


def replace_photos_and_background(page):
    hero_file,roof_file=crop_assets(HERO,ROOFTOP)
    full_page_xref=hero_xref=roof_xref=None
    for item in page.get_images(full=True):
        xref=item[0]
        rects=page.get_image_rects(xref)
        if not rects: continue
        r=rects[0]
        if r.width>page.rect.width*.95 and r.height>page.rect.height*.95:
            full_page_xref=xref
        elif r.width/r.height>2.5:
            hero_xref=xref
        else:
            roof_xref=xref
    if None in (full_page_xref,hero_xref,roof_xref):
        raise ValueError('Could not identify all three template image positions.')
    background=page.parent.extract_image(full_page_xref)['image']
    bg=retint_background(background)
    bgfile=ROOT/'build/.cooling_background.png'
    bg.save(bgfile,optimize=True)
    page.replace_image(full_page_xref,filename=str(bgfile))
    page.replace_image(hero_xref,filename=str(hero_file))
    page.replace_image(roof_xref,filename=str(roof_file))
    for f in (hero_file,roof_file,bgfile):
        try: f.unlink()
        except OSError: pass


def insert_recolored_text(page,lines):
    for line in lines:
        # Keep source text, but replace obsolete river-photo credits with credits for these illustrations.
        if (line['text'].startswith('Foto de río contaminado:')
                or line['text'].startswith('Imágenes ilustrativas')
                or line['text'].startswith('Fotos:')):
            text='Fotos: Nevtug Yalcin/Pexels (39318564); ABC News, Ursula Malone.'
            font=fitz.Font('helv'); size=5.0
            width=font.text_length(text,fontsize=size)
            center=(line['bbox'].x0+line['bbox'].x1)/2
            page.insert_text((center-width/2,957.8),text,fontname='helv',fontsize=size,color=MUTED)
            continue
        for span in line['spans']:
            font='hebo' if 'Bold' in span['font'] else 'helv'
            col=recolor_value(span['color'])
            page.insert_text(span['origin'],span['text'],fontname=font,
                             fontsize=span['size'],color=col,overlay=True)


def main():
    if not PDF.exists() or not HERO.exists() or not ROOFTOP.exists():
        raise FileNotFoundError('PDF template or cooling image assets not found.')
    doc=fitz.open(PDF)
    page=doc[1]
    lines=capture_lines(page)
    clear_text_only(page,lines)
    recolor_shapes(page)
    replace_photos_and_background(page)
    # Soft ice-blue translucent plate keeps the template headline legible over the real photo.
    page.draw_rect(fitz.Rect(190,37,395,128),color=None,
                   fill=(238/255,247/255,250/255),fill_opacity=0.72,overlay=True)
    insert_recolored_text(page,lines)
    tmp=PDF.with_suffix('.tmp.pdf')
    doc.save(tmp,garbage=4,deflate=True)
    doc.close()
    os.replace(tmp,PDF)
    print(PDF)

if __name__=='__main__':
    main()
