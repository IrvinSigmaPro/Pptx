"""Adds small themed, non-obstructive visual accents to both fishbone diagrams
and infographics: color-coded branch nodes and numbered margin badges.
"""
from pathlib import Path
import os
import fitz

ROOT=Path(__file__).resolve().parents[1]
FILES=[
 (ROOT/'Restauracion_Rios_Compilado.pdf',[(23/255,127/255,160/255),(201/255,135/255,24/255),(74/255,140/255,87/255)]),
 (ROOT/'Demanda_Energetica_Refrigeracion_Compilado.pdf',[(32/255,127/255,160/255),(202/255,139/255,45/255),(62/255,138/255,101/255)]),
]

def centered(page,text,cx,baseline,size,color,font='hebo'):
    f=fitz.Font(font)
    w=f.text_length(text,fontsize=size)
    page.insert_text((cx-w/2,baseline),text,fontname=font,fontsize=size,color=color,overlay=True)

def add_badges(path,colors):
    doc=fitz.open(path)
    fish=doc[0]
    # Small multicolor junction nodes clarify each causal branch on the spine.
    for x,color in zip((235.0,393.7,552.25),colors):
        fish.draw_circle((x,317.8),4.8,color=(1,1,1),fill=color,width=1.2,overlay=True)
    info=doc[1]
    # Numbered margin rail links the long-form infographic's major sections.
    info.draw_line((43.5,220),(43.5,780),color=colors[0],width=1.8,overlay=True)
    for i,(y,color) in enumerate(zip((230,500,770),colors),1):
        info.draw_circle((43.5,y),14.5,color=(1,1,1),fill=color,width=1.5,overlay=True)
        centered(info,f'{i:02d}',43.5,y+2.5,6.6,(1,1,1))
    tmp=path.with_suffix('.badges.tmp.pdf')
    doc.save(tmp,garbage=4,deflate=True)
    doc.close();os.replace(tmp,path)

for pdf,colors in FILES: add_badges(pdf,colors)
print('Added theme badges to both diagrams and infographics.')
