#!/usr/bin/env python3
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

ASSETS="_comic_smart_dialogo_es"
OUT="Historieta_Estacionamiento_Inteligente_ESPANOL.pptx"
prs=Presentation()
prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
prs.core_properties.title="Estacionamiento Inteligente - Version en ESPANOL"
BLACK=RGBColor(0x1A,0x1A,0x1A); GREEN=RGBColor(0x3A,0x5F,0x2B); GRAY=RGBColor(0x44,0x44,0x44); BLUE=RGBColor(0x2E,0x5A,0x88)

def bg(s):
    f=s.background.fill; f.solid(); f.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF)
def txt(s,l,t,w,h,text,size=18,bold=False,italic=False,color=BLACK,font="Comic Sans MS",align=PP_ALIGN.LEFT):
    tx=s.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h))
    tf=tx.text_frame; tf.word_wrap=True
    p=tf.paragraphs[0]; p.text=text; p.font.size=Pt(size); p.font.bold=bold; p.font.italic=italic; p.font.color.rgb=color; p.font.name=font; p.alignment=align
    return tx
def hdr(s,text):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(0),Inches(0),prs.slide_width,Inches(0.65))
    sh.fill.solid(); sh.fill.fore_color.rgb=GREEN; sh.line.fill.background()
    txt(s,0.5,0.12,12.3,0.45,text,14,bold=True,color=RGBColor(0xFF,0xFF,0xFF),font="Arial",align=PP_ALIGN.CENTER)
def notes(s,t): s.notes_slide.placeholders[1].text_frame.text=t

# 1 Portada
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"Inglés III  •  Lo que fuimos, lo compartimos  •  WWWS-00")
txt(s,0.6,1.0,7.5,0.8,"El problema del estacionamiento inteligente",34,bold=True)
txt(s,0.6,1.8,7.5,0.5,"La muestra educativa — el proyecto del maestro Olazaran",18,italic=True,color=GRAY)
txt(s,0.6,2.5,7.5,1.4,"Integrantes:  ____________________ ,  ____________________  y  ____________________\nGrupo:  _______     Fecha:  _______________\nDocente evaluador:  ____________________",16)
txt(s,0.6,4.2,7.5,1.0,"Actividad 1.7.1 — Contamos una experiencia escolar\ncon inicio, desarrollo y cierre, en pasado simple.",15,color=GRAY)
s.shapes.add_picture(os.path.join("_comic_smart","panel1.png"),Inches(8.4),Inches(1.0),Inches(4.3),Inches(2.35))
txt(s,0.6,6.7,12.1,0.5,"Hecho por nuestro equipo  •  Versión final (con correcciones de retroalimentación)",13,color=GRAY,align=PP_ALIGN.CENTER)
notes(s,"ORAL (ES): Hola, somos [nombres]. Nuestro cómic es 'El problema del estacionamiento inteligente'. Hace dos semanas tuvimos la muestra educativa. Mis amigos y yo hicimos un estacionamiento inteligente para el maestro Olazaran. Les vamos a contar qué pasó.")

comic=[
 ("panel1_dialogo.png","Viñeta 1  •  INICIO","Verbos en pasado: tuvimos, hicimos, estábamos","ORAL: Hace dos semanas tuvimos la muestra educativa. Mis amigos y yo hicimos un estacionamiento inteligente para el proyecto del maestro Olazaran. ¡Estábamos muy emocionados!"),
 ("panel2_dialogo.png","Viñeta 2  •  INICIO","Verbos en pasado: estaba, intentamos","ORAL: El día de la muestra, nuestro proyecto todavía no estaba terminado. Primero, intentamos terminarlo por la mañana."),
 ("panel3_dialogo.png","Viñeta 3  •  DESARROLLO","Verbos en pasado: vimos, encendía, revisamos","ORAL: Entonces, de pronto, vimos un problema. La pantalla no encendía. Revisamos los cables y vimos un error en la conexión del cableado."),
 ("panel4_dialogo.png","Viñeta 4  •  DESARROLLO","Verbos en pasado: vino, dijo, sentíamos","ORAL: Después de eso, el maestro vino y nos dijo que nos apuráramos. La muestra empezaba a la 1 p.m. Nos sentíamos muy nerviosos."),
 ("panel5_dialogo.png","Viñeta 5  •  DESARROLLO","Verbos en pasado: apuramos, arreglábamos, aparecía","ORAL: Más tarde, nos apuramos para terminar, pero cuando arreglábamos un fallo, aparecía otro. Trabajamos juntos y no nos rendimos."),
 ("panel6_dialogo.png","Viñeta 6  •  CIERRE","Verbos en pasado: terminamos, presentamos, funcionó, sentimos","ORAL: Finalmente, diez minutos antes de la muestra, terminamos el proyecto y lo presentamos. ¡Funcionó muy bien! Nos sentimos orgullosos y felices. ¡Gracias!"),
]
for img,h,verbs,oral in comic:
    s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,f"{h}  •  Lo que fuimos, lo compartimos")
    s.shapes.add_picture(os.path.join(ASSETS,img),Inches(2.2),Inches(0.85),Inches(8.9),Inches(6.25))
    txt(s,0.5,7.05,12.3,0.35,verbs,12,italic=True,color=BLUE,align=PP_ALIGN.CENTER)
    notes(s,oral)

# Reflexión mejorada (Excelente: qué pasó, por qué importante, qué aprendí, emociones, consecuencias, interpretación)
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"Mi reflexión  •  Reflexión (10%)")
txt(s,0.7,0.95,11.9,0.5,"Qué pasó, por qué fue importante y qué aprendí",26,bold=True)
box=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(1.55),Inches(11.9),Inches(4.3))
box.fill.solid(); box.fill.fore_color.rgb=RGBColor(0xF7,0xF7,0xF7); box.line.color.rgb=BLACK; box.line.width=Pt(1.5)
txt(s,1.0,1.7,11.3,4.0,
    "Qué pasó: La pantalla no encendía por un error en la conexión del cableado. Lo arreglamos diez minutos antes de la muestra y presentamos nuestro estacionamiento inteligente.\n"
    "Por qué fue importante: Aprendimos a trabajar bajo presión y a revisar nuestro trabajo con cuidado, con el tiempo en contra.\n"
    "Qué aprendí: Cuando tenemos un problema, podemos resolverlo si trabajamos juntos, mantenemos la calma y no nos rendimos.\n"
    "Cómo me sentí: Al principio me sentí nervioso y preocupado. A la mitad me sentí estresado. Al final me sentí orgulloso y feliz.\n"
    "Consecuencia: Nuestro proyecto funcionó muy bien y mucha gente lo vio. Nunca voy a olvidar este día.",
    16)
notes(s,"ORAL (ES): Lo que pasó fue que la pantalla no encendía. Fue importante porque aprendimos a trabajar bajo presión. Aprendí a mantener la calma y a trabajar en equipo. Al principio me sentí nervioso, al final me sentí orgulloso. ¡Gracias!")

# Feedback / retroalimentación (clave para Excelente en 4 indicadores)
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"Retroalimentación que recibimos")
txt(s,0.7,0.95,11.9,0.5,"Cómo mejoramos: de la primera versión a la versión final",24,bold=True)
# dos cajas
b1=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(1.6),Inches(5.9),Inches(3.8))
b1.fill.solid(); b1.fill.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF); b1.line.color.rgb=BLACK
txt(s,1.0,1.8,5.3,3.4,"Primera versión (práctica):\n• Repetíamos 'and' muchas veces\n• Olvidamos los conectores\n• Algunos verbos en pasado estaban mal\n• La historia no estaba en orden",16)
b2=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(6.9),Inches(1.6),Inches(5.7),Inches(3.8))
b2.fill.solid(); b2.fill.fore_color.rgb=RGBColor(0xE8,0xF5,0xE9); b2.line.color.rgb=BLACK
txt(s,7.2,1.8,5.1,3.4,"Versión final (con retroalimentación):\n• Agregamos: First, Then, After that, Later, Finally\n• Corregimos: had, made, saw, felt, came...\n• Organizamos: Inicio → Desarrollo → Cierre\n• Practicamos la narración oral",16)
txt(s,0.7,5.7,11.9,1.2,"Roles del equipo:  [Nombre 1] dibujó las viñetas 1-2  •  [Nombre 2] escribió el texto  •  [Nombre 3] presentó y revisó los verbos. Nos escuchamos y corregimos los errores juntos.",15,italic=True,color=GRAY)
notes(s,"ORAL (ES): En nuestra primera versión olvidamos los conectores. Con la retroalimentación de nuestro maestro y compañeros, los corregimos. Esta es nuestra versión final. ¡Gracias!")

# Vocabulario final
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"Fin  •  Gracias por leer nuestro cómic")
txt(s,0.7,1.0,11.9,0.6,"Palabras que usamos",26,bold=True)
b1=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(1.7),Inches(5.9),Inches(3.4))
b1.fill.solid(); b1.fill.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF); b1.line.color.rgb=BLACK
txt(s,1.0,1.9,5.3,3.0,"Verbos irregulares en pasado:\n• have → had\n• make → made\n• see → saw\n• feel → felt\n• think → thought\n• come → came\n• lose → lost\n• learn → learned",16)
b2=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(6.9),Inches(1.7),Inches(5.7),Inches(3.4))
b2.fill.solid(); b2.fill.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF); b2.line.color.rgb=BLACK
txt(s,7.2,1.9,5.1,3.0,"Conectores narrativos:\n• First\n• Then\n• Suddenly\n• After that\n• Later\n• Finally",16)
txt(s,0.7,5.4,11.9,1.4,"Este cómic cuenta una experiencia escolar real con inicio, desarrollo y cierre, en pasado simple, con conectores y trabajo en equipo. ¡Gracias!",15,italic=True,color=GRAY)
notes(s,"ORAL (ES): Estos son los verbos irregulares y los conectores que usamos. ¡Gracias por su atención!")

prs.save(OUT)
print(f"Guardado: {OUT} con {len(prs.slides)} diapositivas")
