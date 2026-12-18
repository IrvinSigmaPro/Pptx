"""Ensure both compiled learning materials include ecosystem restoration and
technology to reduce environmental degradation in their fishbone, infographic,
and essay sections. The river project already covers these items; the cooling
project receives focused additions where its topic was incomplete.
"""
from pathlib import Path
import os
import fitz

ROOT=Path(__file__).resolve().parents[1]
COOL=ROOT/'Demanda_Energetica_Refrigeracion_Compilado.pdf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def rgb(h):
    h=h.lstrip('#')
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))


def line_text(line):
    return ''.join(s['text'] for s in line['spans']).strip()


def find_lines(page,wanted):
    found={}
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block: continue
        for line in block['lines']:
            text=line_text(line)
            if text in wanted:
                found[text]=line
    missing=set(wanted)-set(found)
    if missing: raise ValueError(f'Missing expected text lines: {sorted(missing)}')
    return found


def erase_lines(page,lines):
    for line in lines:
        for span in line['spans']:
            page.add_redact_annot(fitz.Rect(span['bbox']),fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)


def insert_centered(page,text,cx,baseline,size,color,bold=True):
    fontfile=BOLD if bold else REG
    font=fitz.Font(fontfile=fontfile)
    width=font.text_length(text,fontsize=size)
    page.insert_text((cx-width/2,baseline),text,fontname='TopicBold' if bold else 'TopicRegular',
                     fontfile=fontfile,fontsize=size,color=color,overlay=True)


def enrich_cooling_fishbone(page):
    if 'APLICACIONES TECNOLÓGICAS PARA REDUCIR EL DETERIORO AMBIENTAL' in page.get_text():
        return
    old={
      'subtitle':'REFRIGERACIÓN EFICIENTE Y REDUCCIÓN DE IMPACTOS',
      'solution_title':'DISEÑO + NATURALEZA',
      'sensor_line_1':'Usar termostatos y controles',
      'sensor_line_2':'para ajustar horarios.',
    }
    lines=find_lines(page,list(old.values()))
    erase_lines(page,list(lines.values()))
    # Explicitly name the technology application and ecosystem-restoration scope.
    insert_centered(page,'APLICACIONES TECNOLÓGICAS PARA REDUCIR EL DETERIORO AMBIENTAL',
                    432,127.0,10.5,rgb('#356A7C'),True)
    insert_centered(page,'RESTAURAR ECOSISTEMAS',399.2,372.0,8.0,rgb('#FFFFFF'),True)
    insert_centered(page,'Aplicar sensores y tecnología',248.5,460.0,7.8,rgb('#FFFFFF'),False)
    insert_centered(page,'reduce el deterioro ambiental.',248.5,474.0,7.8,rgb('#FFFFFF'),False)


def replace_lines_on_infographic(page):
    # Redact complete text bands rather than individual line boxes: the original
    # line spacing is tight and line boxes touch, so band replacement avoids scraps.
    for rect in [fitz.Rect(90,487,241,540),fitz.Rect(90,586,241,696)]:
        page.add_redact_annot(rect,fill=None,cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)
    ink=(2439496>>16&255)/255,(2439496>>8&255)/255,(2439496&255)/255
    def put(text,x,y,font='helv',size=7.0):
        page.insert_text((x,y),text,fontname=font,fontsize=size,color=ink,overlay=True)
    # Technology block: retain the comfort advice and make the application to
    # environmental deterioration explicit in the same available panel height.
    put('evita enfriar más de lo necesario.',96.0,491.01,'hebo',7.15)
    put('En edificios grandes, sensores y controles',96.0,499.51,'helv',7.15)
    put('coordinan horarios y miden consumo;',96.0,508.01,'helv',7.15)
    put('son aplicaciones tecnológicas que',96.0,516.51,'helv',7.15)
    put('reducen el deterioro ambiental.',96.0,525.01,'helv',7.15)
    # Rebuild the compact solutions list without losing any other original item.
    solution_lines=[
      ('1. Eficiencia: compara el consumo y',596.76,'hebo'),
      ('elige un equipo apropiado al espacio.',605.06,'helv'),
      ('2. Restaurar ecosistemas urbanos',613.36,'helv'),
      ('con árboles y techos verdes reduce el calor.',621.66,'hebo'),
      ('3. Control: programa horarios y evita',629.96,'hebo'),
      ('el uso simultáneo cuando no se necesita.',638.26,'helv'),
      ('Desplazar tareas flexibles fuera del',646.56,'hebo'),
      ('pico puede aliviar la demanda.',654.86,'helv'),
      ('La energía renovable y una red más',663.16,'helv'),
      ('limpia reducen las emisiones asociadas.',671.46,'helv'),
      ('Mantén un nivel de confort adecuado:',679.76,'helv'),
      ('cada espacio requiere horarios propios.',688.06,'helv'),
    ]
    for text,y,font in solution_lines:
        put(text,96.0,y,font,7.0)


def add_essay_callout(page):
    if 'RESTAURACIÓN ECOLÓGICA + TECNOLOGÍA' in page.get_text():
        return
    # A reserved blank area below the conclusion keeps the additional essay passage clear.
    box=fitz.Rect(307.0,614.0,570.0,675.0)
    green=rgb('#2F8066')
    page.draw_rect(box,color=rgb('#9BCDBA'),fill=rgb('#EFF8F2'),width=0.8,
                   radius=0.06,fill_opacity=0.98,overlay=True)
    page.draw_rect(fitz.Rect(307,614,312,675),color=green,fill=green,width=0.4,
                   radius=0.5,overlay=True)
    page.insert_text((320,627),'RESTAURACIÓN ECOLÓGICA + TECNOLOGÍA',
                     fontname='hebo',fontsize=8.1,color=green,overlay=True)
    lines=[
       'Restaurar arbolado y corredores verdes recupera hábitats',
       'y aporta sombra. Sensores y controles inteligentes,',
       'equipos eficientes y energía renovable reducen',
       'el consumo y el deterioro ambiental.',
    ]
    for i,text in enumerate(lines):
        page.insert_text((320,639+i*8.5),text,fontname='helv',fontsize=6.6,
                         color=rgb('#344E4A'),overlay=True)


def main():
    doc=fitz.open(COOL)
    if len(doc)!=3: raise ValueError('The cooling material should remain a three-page PDF.')
    enrich_cooling_fishbone(doc[0])
    replace_lines_on_infographic(doc[1])
    add_essay_callout(doc[2])
    tmp=COOL.with_suffix('.topics.tmp.pdf')
    doc.save(tmp,garbage=4,deflate=True)
    doc.close()
    os.replace(tmp,COOL)
    print(COOL)

if __name__=='__main__': main()
