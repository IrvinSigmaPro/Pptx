"""Adds subdued thematic photo backgrounds and varied accent colors to page 2
of the river-restoration and refrigeration PDFs, preserving the original text,
page order, local photo placements, and page 1 / page 3 content.

Background photos:
- River: Alex Does Pictures / Pexels, photo 17005430
  https://www.pexels.com/photo/river-flowing-in-green-nature-landscape-17005430/
- Cooling: existing credited Pexels AC image and ABC News rooftop-solar image
"""
from pathlib import Path
from io import BytesIO
import os
import fitz
from PIL import Image, ImageOps, ImageEnhance, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
RIVER_PDF=ROOT/'Restauracion_Rios_Compilado.pdf'
COOL_PDF=ROOT/'Demanda_Energetica_Refrigeracion_Compilado.pdf'
RIVER_PHOTO=ROOT/'build/river_background_pexels.jpg'
COOL_AC=ROOT/'build/cooling_ac_pexels.jpg'
COOL_ROOF=ROOT/'build/green_roof_abc.jpg'
PAGE_SIZE=(960,2016) # 2x raster for 480 x 1008 pt infographic page


def rgb(hexval):
    h=hexval.lstrip('#')
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))

RIVER={
 'base':rgb('#CDE8E5'),'header':rgb('#167C80'),'title':rgb('#E9F5F1'),
 'cards':[
  (rgb('#E5F4F5'),rgb('#6AB6C2'),rgb('#167FA0')),
  (rgb('#FFF1D5'),rgb('#E2B656'),rgb('#C98718')),
  (rgb('#E5F2E2'),rgb('#8AB58A'),rgb('#4A8C57')),
  (rgb('#E6EFF9'),rgb('#8FAFD2'),rgb('#477EB5')),
  (rgb('#F0EAF7'),rgb('#AC96C8'),rgb('#7961A2')),
  (rgb('#E0F3EA'),rgb('#72B69A'),rgb('#248A6F')),
  (rgb('#FFF0E5'),rgb('#E6A47A'),rgb('#CA704D')),
 ],
 'rings':[rgb('#218AA4'),rgb('#49A177'),rgb('#D99B2C')],
 'footer':rgb('#E9F4EF')
}
COOL={
 'base':rgb('#D6EAF0'),'header':rgb('#176F91'),'title':rgb('#EAF5F8'),
 'cards':[
  (rgb('#E4F2F7'),rgb('#76B5CC'),rgb('#207FA0')),
  (rgb('#FFF0D8'),rgb('#E4B66C'),rgb('#CA8B2D')),
  (rgb('#FCEAE7'),rgb('#DB9A8E'),rgb('#C3665A')),
  (rgb('#E5F3EB'),rgb('#82B99B'),rgb('#3E8A65')),
  (rgb('#F0EAF8'),rgb('#B19ACB'),rgb('#8066A6')),
  (rgb('#E0F3F1'),rgb('#74B9AF'),rgb('#218F85')),
  (rgb('#E6EFF8'),rgb('#88A8CD'),rgb('#4E79AA')),
 ],
 'rings':[rgb('#1789A7'),rgb('#E59A34'),rgb('#3D9C78')],
 'footer':rgb('#EAF3F7')
}

# Reused card geometry from the existing infographic template.
CARDS=[
 fitz.Rect(86.4,169.6,268.8,364.8),
 fitz.Rect(278.4,169.6,460.8,288.0),
 fitz.Rect(278.4,297.6,460.8,416.0),
 fitz.Rect(86.4,371.2,268.8,544.0),
 fitz.Rect(278.4,425.6,460.8,576.0),
 fitz.Rect(86.4,553.6,268.8,700.8),
 fitz.Rect(86.4,707.2,464.0,892.8),
]
MAIN=fitz.Rect(76.8,166.4,470.4,707.2)
PILL=fitz.Rect(128.0,144.0,448.0,166.4)
FOOTER=fitz.Rect(86.4,915.2,464.0,992.0)


def cover(im,size,centering=(0.5,0.5)):
    return ImageOps.fit(im.convert('RGB'),size,method=Image.Resampling.LANCZOS,centering=centering)


def wash(im,tint_hex,amount=0.54):
    tint=Image.new('RGB',im.size,tint_hex)
    im=Image.blend(im.convert('RGB'),tint,amount)
    # Keep broad areas bright while retaining visible photographic details.
    return ImageEnhance.Contrast(im).enhance(0.78)


def create_river_bg(path):
    im=Image.open(RIVER_PHOTO)
    im=cover(im,PAGE_SIZE,centering=(0.50,0.52))
    im=wash(im,'#E4F3F0',0.47)
    im.save(path,quality=91,optimize=True)


def create_cooling_bg(path):
    w,h=PAGE_SIZE
    ac=cover(Image.open(COOL_AC),(w,h//2),centering=(0.57,0.5))
    roof=cover(Image.open(COOL_ROOF),(w,h-h//2),centering=(0.5,0.5))
    im=Image.new('RGB',(w,h),'white')
    im.paste(ac,(0,0)); im.paste(roof,(0,h//2))
    # Blend the seam so the page reads as a softly layered photographic backdrop.
    seam=Image.new('RGB',(w,100),'white')
    for y in range(100):
        t=y/99
        top=ac.crop((0,h//2-50+y,w,h//2-49+y)).resize((w,1))
        bot=roof.crop((0,y,w,y+1)).resize((w,1))
        seam.paste(Image.blend(top,bot,t),(0,y))
    im.paste(seam,(0,h//2-50))
    im=wash(im,'#EAF4F7',0.58)
    im.save(path,quality=91,optimize=True)


def extract_lines(page):
    lines=[]
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block: continue
        for line in block['lines']:
            spans=[s for s in line['spans'] if s['text'].strip()]
            if spans:
                lines.append({'spans':spans,'text':''.join(s['text'] for s in spans).strip(),
                              'bbox':fitz.Rect(line['bbox'])})
    return lines


def erase_text(page,lines):
    for line in lines:
        for span in line['spans']:
            page.add_redact_annot(fitz.Rect(span['bbox']),fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)


def source_photo_layers(doc,page):
    """Return unique local photo placements (exclude the page-sized backdrop)."""
    found={}
    for info in page.get_images(full=True):
        xref=info[0]
        for rect in page.get_image_rects(xref):
            if rect.width>page.rect.width*0.95 and rect.height>page.rect.height*0.95:
                continue
            key=tuple(round(v,1) for v in rect)
            # Later image xrefs are the visible replacements on the cooling page.
            found[key]=(xref,fitz.Rect(rect))
    layers=[]
    for xref,rect in found.values():
        try:
            layers.append((doc.extract_image(xref)['image'],rect))
        except Exception:
            continue
    return layers


def replace_page_background(page,image_file):
    # Replace each page-sized image already in the source, avoiding changes to other pages.
    full=[]
    for info in page.get_images(full=True):
        xref=info[0]
        if any(r.width>page.rect.width*0.95 and r.height>page.rect.height*0.95
               for r in page.get_image_rects(xref)):
            full.append(xref)
    if not full:
        raise ValueError('Expected a page-sized background image in the infographic.')
    for xref in sorted(set(full)):
        page.replace_image(xref,filename=str(image_file))


def draw_base_cards(page,palette):
    # Recreate a softly tinted content field and pill, with a different accent for every card.
    page.draw_rect(MAIN,color=palette['base'],fill=palette['base'],width=1.3,
                   radius=0.03,fill_opacity=0.74,stroke_opacity=0.9,overlay=True)
    page.draw_rect(PILL,color=palette['header'],fill=palette['header'],width=1,
                   radius=0.5,overlay=True)
    for rect,(fill,border,accent) in zip(CARDS,palette['cards']):
        page.draw_rect(rect,color=border,fill=fill,width=1.15,radius=0.065,
                       fill_opacity=0.94,stroke_opacity=0.95,overlay=True)
        # Color tabs make the palette visible at a glance without crowding copy.
        page.draw_rect(fitz.Rect(rect.x0+12,rect.y0+4,rect.x1-12,rect.y0+8),
                       color=accent,fill=accent,width=0.4,radius=0.5,overlay=True)
    # Three contrasting indicator rings: blue, green/teal, and amber.
    centers=[(156.8,790.4),(275.2,790.4),(393.6,790.4)]
    for center,color in zip(centers,palette['rings']):
        page.draw_circle(center,39,color=color,fill=None,width=4.2,overlay=True)
        page.draw_circle((center[0]-1,center[1]-1),42,color=tuple(0.72*c+0.28 for c in color),
                         fill=None,width=1.5,overlay=True)
    page.draw_rect(FOOTER,color=palette['cards'][0][1],fill=palette['footer'],width=1.0,
                   radius=0.06,fill_opacity=0.94,overlay=True)
    # Soft title plate makes the image-backed headline readable while keeping the photo visible.
    title_box=fitz.Rect(150,38,405,128)
    page.draw_rect(title_box,color=None,fill=palette['title'],radius=0.08,
                   fill_opacity=0.78,overlay=True)


def header_color(line,palette_name):
    t=line.lower()
    if any(k in t for k in ['problema local','reto energético']): return rgb('#187D9C' if palette_name=='cool' else '#167FA0')
    if 'causas' in t: return rgb('#C98718' if palette_name=='river' else '#CA8B2D')
    if 'efectos' in t: return rgb('#4A8C57' if palette_name=='river' else '#C3665A')
    if 'tecnología útil' in t: return rgb('#477EB5' if palette_name=='river' else '#3E8A65')
    if 'normativa vigente' in t: return rgb('#7961A2' if palette_name=='river' else '#8066A6')
    if 'soluciones' in t: return rgb('#248A6F' if palette_name=='river' else '#218F85')
    if 'indicadores' in t: return rgb('#167FA0' if palette_name=='river' else '#207FA0')
    if 'fuentes consultadas' in t: return rgb('#167C80' if palette_name=='river' else '#176F91')
    return None


def reinsert_text(page,lines,is_river=False):
    for line in lines:
        text=line['text']
        # Add attribution for the full-page Pexels river background to the existing photo credit line.
        if is_river and text.startswith('Foto de río contaminado:'):
            new='Fotos: Collab Media/Pexels; WA Ecology/Port of Tacoma; Alex Does Pictures/Pexels (17005430).'
            font=fitz.Font('helv'); size=line['spans'][0]['size']
            width=font.text_length(new,fontsize=size)
            page.insert_text((240-width/2,line['spans'][0]['origin'][1]),new,
                             fontname='helv',fontsize=size,color=rgb('#59766D'),overlay=True)
            continue
        col=header_color(text,'river' if is_river else 'cool')
        for span in line['spans']:
            font='hebo' if 'Bold' in span['font'] else 'helv'
            color=col or ((span['color']>>16&255)/255,(span['color']>>8&255)/255,(span['color']&255)/255)
            page.insert_text(span['origin'],span['text'],fontname=font,fontsize=span['size'],
                             color=color,overlay=True)


def apply_one(pdf_path,bg_path,palette,is_river=False):
    doc=fitz.open(pdf_path)
    page=doc[1]
    lines=extract_lines(page)
    photos=source_photo_layers(doc,page)
    erase_text(page,lines)
    # Add a faded web-photo collage over the old one-color template background.
    page.insert_image(page.rect,filename=str(bg_path),keep_proportion=False,overlay=True)
    # Put the original local theme photos back above the backdrop and below the new card frames.
    for img,rect in photos:
        page.insert_image(rect,stream=img,keep_proportion=False,overlay=True)
    draw_base_cards(page,palette)
    reinsert_text(page,lines,is_river=is_river)
    tmp=pdf_path.with_suffix('.decorated.tmp.pdf')
    doc.save(tmp,garbage=4,deflate=True)
    doc.close()
    os.replace(tmp,pdf_path)


def main():
    if not all(p.exists() for p in [RIVER_PDF,COOL_PDF,RIVER_PHOTO,COOL_AC,COOL_ROOF]):
        raise FileNotFoundError('An infographic PDF or credited source image is missing.')
    river_bg=ROOT/'build/.river_fullpage_bg.jpg'
    cool_bg=ROOT/'build/.cooling_fullpage_bg.jpg'
    create_river_bg(river_bg)
    create_cooling_bg(cool_bg)
    apply_one(RIVER_PDF,river_bg,RIVER,is_river=True)
    apply_one(COOL_PDF,cool_bg,COOL,is_river=False)
    for p in (river_bg,cool_bg):
        try: p.unlink()
        except OSError: pass
    print('Updated both infographic pages.')

if __name__=='__main__': main()
