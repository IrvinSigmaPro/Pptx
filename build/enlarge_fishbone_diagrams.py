"""Enlarge and expand only page 1 (the fishbone diagram) in both supplied PDFs.
The fishbone geometry/background stays from each original template; existing
vector panels are recolored in place and the other pages are left untouched.
"""
from pathlib import Path
import os
import fitz
from PIL import Image, ImageOps, ImageEnhance

ROOT=Path(__file__).resolve().parents[1]
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

RIVER={
    'title':'#185B4B','subtitle':'#426B59','axis':'#178AA1','branch':'#80B9A0',
    'tail':'#D28A38','head':'#124E61',
    # Distinct high-contrast hues for the three causes and three solutions.
    'cards':['#24788A','#A85C26','#36724E','#3A805D','#346C9B','#605C96'],
    'accent':['#8DE0E0','#FFD17A','#A5DB98','#A4E0B8','#9CC9F0','#C9B3EE'],
}
COOLING={
    'title':'#19566A','subtitle':'#356A7C','axis':'#E3A747','branch':'#48A7B2',
    'tail':'#E9963A','head':'#17465E',
    'cards':['#B45A2A','#2D718F','#9E4C4B','#287A6B','#5C7A4A','#465F93'],
    'accent':['#FFD18C','#9AD8EF','#F0A6A0','#9CE0CC','#C5E19B','#B9C9F2'],
}


def rgb(hexcolor):
    h=hexcolor.lstrip('#')
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))


def centered(page,text,cx,baseline,size,color,bold=True,maxw=None):
    fontfile=BOLD if bold else REG
    font=fitz.Font(fontfile=fontfile)
    width=font.text_length(text,fontsize=size)
    if maxw is not None and width>maxw:
        raise ValueError(f'Fishbone text too wide ({width:.1f}>{maxw:.1f}): {text}')
    page.insert_text((cx-width/2,baseline),text,fontname='DVB' if bold else 'DV',
                     fontfile=fontfile,fontsize=size,color=rgb(color),overlay=True)


def erase_page_text(page):
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block:
            continue
        for line in block['lines']:
            for span in line['spans']:
                if span['text'].strip():
                    page.add_redact_annot(fitz.Rect(span['bbox']),fill=None,cross_out=False)
    for link in page.get_links():
        page.delete_link(link)
    page.apply_redactions(images=0,graphics=0,text=0)


def recolor_existing_diagram(page,palette):
    """Overlay the exact existing paths in new topic colors, preserving geometry."""
    drawings=page.get_drawings()
    if len(drawings)<15:
        raise ValueError('The supplied fishbone template geometry was not found.')
    # Original order: spine, tail, six branches, six slanted cards, effect arrow.
    axis=drawings[0]['items'][0]
    page.draw_line(axis[1],axis[2],color=rgb(palette['axis']),width=3.0,overlay=True)
    tail=drawings[1]['items']
    pts=[tail[0][1]]+[item[2] for item in tail]
    page.draw_polyline(pts,color=rgb(palette['tail']),fill=rgb(palette['tail']),width=0,
                       closePath=True,overlay=True)
    for idx in range(2,8):
        item=drawings[idx]['items'][0]
        page.draw_line(item[1],item[2],color=rgb(palette['branch']),width=1.7,overlay=True)
    for i,idx in enumerate(range(8,14)):
        items=drawings[idx]['items']
        pts=[items[0][1]]+[item[2] for item in items]
        col=rgb(palette['cards'][i])
        page.draw_polyline(pts,color=col,fill=col,width=0,closePath=True,overlay=True)
    arrow=drawings[14]['items']
    pts=[arrow[0][1]]+[item[2] for item in arrow]
    col=rgb(palette['head'])
    page.draw_polyline(pts,color=col,fill=col,width=0,closePath=True,overlay=True)


def make_theme_background(kind):
    """Create a soft full-page photo wash from the credited web photos."""
    river=ROOT/'build/river_background_pexels.jpg'
    ac=ROOT/'build/cooling_ac_pexels.jpg'
    roof=ROOT/'build/green_roof_abc.jpg'
    size=(1728,1120)
    if kind=='river':
        source=ImageOps.fit(Image.open(river).convert('RGB'),size,
                            method=Image.Resampling.LANCZOS,centering=(0.5,0.52))
        tint='#F2F9F6'
        alpha=0.67
    else:
        a=ImageOps.fit(Image.open(ac).convert('RGB'),size,
                       method=Image.Resampling.LANCZOS,centering=(0.55,0.5))
        b=ImageOps.fit(Image.open(roof).convert('RGB'),size,
                       method=Image.Resampling.LANCZOS,centering=(0.5,0.5))
        source=Image.blend(a,b,0.42)
        tint='#F0F8FA'
        alpha=0.72
    bg=Image.blend(source,Image.new('RGB',size,tint),alpha)
    bg=ImageEnhance.Contrast(bg).enhance(0.78)
    out=ROOT/f'build/.fishbone_{kind}_background.jpg'
    bg.save(out,quality=91,optimize=True)
    return out


def replace_fishbone_background(page,kind):
    bg=make_theme_background(kind)
    xrefs=[]
    for info in page.get_images(full=True):
        xref=info[0]
        if any(r.width>page.rect.width*0.80 and r.height>page.rect.height*0.90
               for r in page.get_image_rects(xref)):
            xrefs.append(xref)
    if not xrefs:
        raise ValueError('Could not find the original full-page fishbone background.')
    for xref in sorted(set(xrefs)):
        page.replace_image(xref,filename=str(bg))
    return bg


def add_color_accents(page,palette):
    # Fine bright strokes sit in the empty top margin of each six fishbone cards.
    xs=[(171.4,317.2),(329.9,475.7),(488.5,634.3)]
    for row_y,colors in [(182.5,palette['accent'][:3]),(338.5,palette['accent'][3:])]:
        for (x0,x1),color in zip(xs,colors):
            page.draw_line((x0+13,row_y),(x1-13,row_y),color=rgb(color),width=3.0,overlay=True)


def add_content(page,profile):
    palette=profile['palette']
    # Larger title and subtitle, centered in the exact original header area.
    centered(page,profile['title'],432,90,19.0,palette['title'],maxw=650)
    centered(page,profile['subtitle'],432,127.0,11.5,palette['subtitle'],maxw=500)

    # Text centers follow the trapezoid's slanted sides at each baseline, so the
    # copy stays centered inside the original panels rather than drifting out.
    top_shapes=[(171.3925,302.6075,189.6168,317.1869),
                (329.9439,461.1589,348.1682,475.7383),
                (488.4953,619.7103,506.7196,634.2897)]
    lower_shapes=top_shapes
    def panel_center(i,y,lower=False):
        xlt,xrt,xlb,xrb=lower_shapes[i] if lower else top_shapes[i]
        ytop,ybot=(328.7477,514.6355) if lower else (173.8411,314.1682)
        t=max(0,min(1,(y-ytop)/(ybot-ytop)))
        return ((xlt+(xlb-xlt)*t)+(xrt+(xrb-xrt)*t))/2

    for i in range(3):
        cx=panel_center(i,192.5)
        centered(page,profile['top_titles'][i],cx,192.5,9.0,'#FFFFFF',maxw=123)
        centered(page,'CAUSA',panel_center(i,215),215,8.0,'#FFFFFF',maxw=100)
        page.draw_line((cx-11,220),(cx+11,220),color=rgb(palette['accent'][i]),width=1.1,overlay=True)
        for y,text in zip([230,241,252],profile['causes'][i]):
            centered(page,text,panel_center(i,y),y,7.7,'#FFFFFF',bold=False,maxw=127)
        centered(page,'EFECTO',panel_center(i,265),265,8.0,'#FFFFFF',maxw=100)
        page.draw_line((cx-11,270),(cx+11,270),color=rgb(palette['accent'][i]),width=1.1,overlay=True)
        for y,text in zip([277,288,299,310],profile['effects'][i]):
            centered(page,text,panel_center(i,y),y,7.7,'#FFFFFF',bold=False,maxw=127)

    for i in range(3):
        cx=panel_center(i,351,lower=True)
        centered(page,f'SOLUCIÓN {i+1}',cx,351,8.0,'#FFFFFF',maxw=105)
        centered(page,profile['solution_titles'][i],panel_center(i,372,True),372,8.2,'#FFFFFF',maxw=126)
        page.draw_line((cx-13,379),(cx+13,379),color=rgb(palette['accent'][i+3]),width=1.2,overlay=True)
        for y,text in zip([404,418,432,446,460,474,488],profile['solutions'][i]):
            centered(page,text,panel_center(i,y,True),y,7.8,'#FFFFFF',bold=False,maxw=127)

    # Effect label in the existing right-hand arrow.
    cx=727.2
    centered(page,profile['effect_head'],cx,304.0,6.3,'#FFFFFF',maxw=83)
    for y,text in zip([322.0,340.0],profile['effect_lines']):
        centered(page,text,cx,y,6.1,'#FFFFFF',maxw=85)


RIVER_PROFILE={
    'palette':RIVER,
    'title':'DETERIORO AMBIENTAL EN RÍOS Y ARROYOS LOCALES',
    'subtitle':'RESTAURACIÓN DE ECOSISTEMAS Y TECNOLOGÍA AMBIENTAL',
    'top_titles':['AGUAS RESIDUALES','BASURA Y PLÁSTICOS','MENOS VEGETACIÓN'],
    'causes':[
        ['Drenajes sin tratar vierten','patógenos y químicos al río;','también llegan aceites.'],
        ['Basura y plásticos bajan','por lluvia desde calles y','barrancas hasta los cauces.'],
        ['Tala y expansión urbana','quitan vegetación ribereña;','agroquímicos contaminan.'],
    ],
    'effects':[
        ['Baja el oxígeno; mueren peces','y patógenos elevan el riesgo','de enfermedad en quien usa','el agua.'],
        ['Basura puede obstruir cauces','y agravar inundaciones;','microplásticos dañan fauna;','sedimentos cubren hábitats.'],
        ['Se erosiona el suelo y sube','la temperatura del agua;','se pierden refugios y baja','la recarga de acuíferos.'],
    ],
    'solution_titles':['RESTAURAR RIBERAS','TRATAMIENTO DEL AGUA','MONITOREO INTELIGENTE'],
    'solutions':[
        ['Plantar especies nativas;','raíces fijan suelo; dan sombra.','Panel solar alimenta bomba','de riego en época seca.','Sensor mide humedad','y orienta cuándo regar.','Revisar supervivencia.'],
        ['Biofiltros retienen sólidos;','microbios degradan residuos.','Humedales usan plantas;','microbios depuran el agua.','Panel solar alimenta bombas','y aireadores eficientes.','Analizar y reusar según norma.'],
        ['Sondas miden pH, turbidez;','temperatura y oxígeno disuelto.','Alertas guían muestreos;','laboratorio confirma calidad.','Drones y mapas SIG ubican','descargas y erosión ribereña.','Comparar puntos y fechas.'],
    ],
    'effect_head':'PROBLEMA CENTRAL',
    'effect_lines':['DETERIORO DE','ECOSISTEMAS'],
}

COOLING_PROFILE={
    'palette':COOLING,
    'title':'AUMENTO DE LA DEMANDA ENERGÉTICA',
    'subtitle':'APLICACIONES TECNOLÓGICAS PARA REDUCIR EL DETERIORO AMBIENTAL',
    'top_titles':['MÁS DÍAS DE CALOR','MÁS EQUIPOS','EDIFICIOS CALUROSOS'],
    'causes':[
        ['Olas de calor prolongadas','alargan el uso del aire','acondicionado.'],
        ['Más equipos de enfriamiento','en hogares, comercios y','hospitales funcionan a la vez.'],
        ['Techos sin aislamiento,','poca sombra y filtraciones','dejan entrar más calor.'],
    ],
    'effects':[
        ['Suben consumo y pico','eléctrico por la tarde;','la red puede saturarse','y subir la tarifa.'],
        ['Crece demanda y costo;','si la red quema gas o carbón,','suben gases de efecto','invernadero y contaminación.'],
        ['Los equipos trabajan más','y expulsan calor al barrio;','la fuga de refrigerante','daña el clima directamente.'],
    ],
    'solution_titles':['EFICIENCIA ENERGÉTICA','DISEÑO TÉRMICO URBANO','PANELES SOLARES + RED'],
    'solutions':[
        ['Inverter regula potencia','del compresor según demanda.','Filtros y serpentines limpios','mejoran flujo y rendimiento.','Termostato mide temperatura;','regula el encendido por calor.','Técnico revisa fugas.'],
        ['Árboles dan sombra urbana;','techos verdes reducen calor.','Cubiertas reflectantes y','aislamiento frenan calor.','Sensor mide temperatura;','control ventila solo si','afuera está fresco y seguro.'],
        ['Paneles solares generan','electricidad para el equipo;','aportan energía de día.','Control escalona cargas','flexibles para bajar el pico.','Técnicos detectan fugas;','recuperan refrigerante.'],
    ],
    'effect_head':'EFECTO',
    'effect_lines':['PICOS DE DEMANDA','Y MÁS EMISIONES'],
}


def update_one(path,profile):
    doc=fitz.open(path)
    if len(doc)<1 or doc[0].rect.width!=864:
        raise ValueError(f'Unexpected fishbone template dimensions: {path}')
    page=doc[0]
    kind='cooling' if 'Demanda_Energetica_Refrigeracion' in path.name else 'river'
    bg=replace_fishbone_background(page,kind)
    erase_page_text(page)
    recolor_existing_diagram(page,profile['palette'])
    add_color_accents(page,profile['palette'])
    add_content(page,profile)
    meta=doc.metadata
    if kind=='cooling':
        meta['title']='Aumento de la demanda energética para la refrigeración'
    else:
        meta['title']='Restauración de ecosistemas y tecnología ambiental'
    doc.set_metadata(meta)
    tmp=path.with_suffix('.tmp.pdf')
    doc.save(tmp,garbage=4,deflate=True)
    doc.close()
    os.replace(tmp,path)
    try: bg.unlink()
    except OSError: pass


def main():
    update_one(ROOT/'Restauracion_Rios_Compilado.pdf',RIVER_PROFILE)
    update_one(ROOT/'Demanda_Energetica_Refrigeracion_Compilado.pdf',COOLING_PROFILE)
    print('Updated the fishbone page in both supplied PDFs.')

if __name__=='__main__':
    main()
