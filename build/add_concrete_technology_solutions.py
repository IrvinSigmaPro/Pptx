"""Adds explicit, practical technological solutions (including solar-powered
pumps/panels) to both fishbone diagrams and both infographics, while preserving
the three-page layout, visuals, and all surrounding copy.
"""
from pathlib import Path
import os
import fitz
ROOT=Path(__file__).resolve().parents[1]
RIVER=ROOT/'Restauracion_Rios_Compilado.pdf'
COOL=ROOT/'Demanda_Energetica_Refrigeracion_Compilado.pdf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
DARK=(37/255,61/255,70/255)
WHITE=(1,1,1)


def get_lines(page, targets):
    found={}
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block:continue
        for line in block['lines']:
            text=''.join(s['text'] for s in line['spans']).strip()
            if text in targets:found[text]=line
    missing=set(targets)-set(found)
    if missing:raise ValueError(f'Missing lines: {sorted(missing)}')
    return found


def erase_spans(page,lines):
    for line in lines:
        for span in line['spans']:
            page.add_redact_annot(fitz.Rect(span['bbox']),fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)


def centered(page,text,cx,y,size,bold=False,color=WHITE):
    fontfile=BOLD if bold else REG
    font=fitz.Font(fontfile=fontfile)
    width=font.text_length(text,fontsize=size)
    page.insert_text((cx-width/2,y),text,fontname='TechBold' if bold else 'TechRegular',
                     fontfile=fontfile,fontsize=size,color=color,overlay=True)


def update_river_fishbone(page):
    old=['Monitorear supervivencia y','retirar invasoras con cuidado.','Sumar vecinos y autoridades.']
    lines=get_lines(page,old)
    erase_spans(page,list(lines.values()))
    # Solar-powered irrigation plus moisture sensing are concrete support for replanting.
    for text,y in [('Bombas solares apoyan riego;',460.0),
                   ('sensores miden humedad y',474.0),
                   ('monitorean supervivencia.',488.0)]:
        centered(page,text,249.0,y,7.8,False)


def update_river_infographic(page):
    # The treatment block has tight leading. Replace the whole lower half of the
    # text band and restore its verification steps after adding a solar-powered option.
    page.add_redact_annot(fitz.Rect(90,451,262,532),fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)
    lines=[
      ('sedimentación para sólidos, y tratamiento biológico',457.01,'helv',7.15),
      ('Según caudal: biofiltros y bombas',465.51,'helv',7.15),
      ('con paneles solares bajan consumo;',474.01,'helv',7.15),
      ('humedales requieren diseño y mantenimiento;',482.51,'helv',7.15),
      ('desinfectar/reutilizar según reglas aplicables.',491.01,'helv',7.15),
      ('3. Verificar: comparar muestras antes/después;',499.51,'hebo',7.15),
      ('laboratorio analiza DQO/COT, color o toxicidad',508.01,'helv',7.15),
      ('cuando aplique. Los sensores orientan, pero no',516.51,'helv',7.15),
      ('certifican cumplimiento.',525.01,'helv',7.15),
    ]
    for text,y,font,size in lines:
        page.insert_text((96,y),text,fontname=font,fontsize=size,color=DARK,overlay=True)


def update_cooling_fishbone(page):
    old=['Integrar energía solar y','gestión de demanda.']
    lines=get_lines(page,old)
    erase_spans(page,list(lines.values()))
    for text,y in [('Integrar paneles solares y',432.0),
                   ('gestionar la demanda.',446.0)]:
        centered(page,text,563.2,y,7.8,False)


def update_cooling_infographic(page):
    # Redact a complete band because the original infographic uses tight line spacing.
    page.add_redact_annot(fitz.Rect(90,652,241,696),fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)
    entries=[
      ('pico puede aliviar la demanda.',654.86,'helv',7.0),
      ('Paneles solares y red inteligente',663.16,'helv',7.0),
      ('reducen emisiones y picos eléctricos.',671.46,'helv',7.0),
      ('Mantén un nivel de confort adecuado:',679.76,'helv',7.0),
      ('cada espacio requiere horarios propios.',688.06,'helv',7.0),
    ]
    for text,y,font,size in entries:
        page.insert_text((96,y),text,fontname=font,fontsize=size,color=DARK,overlay=True)


def main():
    d=fitz.open(RIVER)
    if len(d)!=3:raise ValueError('River project must remain three pages.')
    update_river_fishbone(d[0]);update_river_infographic(d[1])
    tmp=RIVER.with_suffix('.tech.tmp.pdf');d.save(tmp,garbage=4,deflate=True);d.close();os.replace(tmp,RIVER)

    d=fitz.open(COOL)
    if len(d)!=3:raise ValueError('Cooling project must remain three pages.')
    update_cooling_fishbone(d[0]);update_cooling_infographic(d[1])
    tmp=COOL.with_suffix('.tech.tmp.pdf');d.save(tmp,garbage=4,deflate=True);d.close();os.replace(tmp,COOL)
    print('Updated technology solutions in both diagrams and both infographics.')

if __name__=='__main__':main()
