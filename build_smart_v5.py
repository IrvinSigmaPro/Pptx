#!/usr/bin/env python3
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

ASSETS="_comic_smart_dialogo"
OUT="Historieta_Ingles_III_Estacionamiento_Inteligente_FINAL.pptx"
prs=Presentation()
prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
prs.core_properties.title="What we were, we share - The Smart Parking Problem (FINAL - rubrica completa, teacher male, dialogues)"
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
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"Inglés III  •  What we were, we share  •  WWWS-00")
txt(s,0.6,1.0,7.5,0.8,"The Smart Parking Problem",40,bold=True)
txt(s,0.6,1.8,7.5,0.5,"The school exhibition — Teacher Olazaran's project",18,italic=True,color=GRAY)
txt(s,0.6,2.5,7.5,1.4,"By:  ____________________ ,  ____________________  y  ____________________\nGrupo:  _______     Fecha:  _______________\nDocente evaluador:  ____________________",16)
txt(s,0.6,4.2,7.5,1.0,"Actividad 1.7.1 — We tell a school experience\nwith beginning, development and ending, in past simple.",15,color=GRAY)
s.shapes.add_picture(os.path.join("_comic_smart","panel1.png"),Inches(8.4),Inches(1.0),Inches(4.3),Inches(2.35))
txt(s,0.6,6.7,12.1,0.5,"Made by our team  •  Final version (with feedback corrections)",13,color=GRAY,align=PP_ALIGN.CENTER)
notes(s,"ORAL: Hi, we are [names]. Our comic is 'The Smart Parking Problem'. Two weeks ago we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran. Let's tell you what happened.")

comic=[
 ("panel1_dialogo.png","Panel 1  •  BEGINNING","Past verbs: had, made, were","ORAL: Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited."),
 ("panel2_dialogo.png","Panel 2  •  BEGINNING","Past verbs: was, tried","ORAL: On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning."),
 ("panel3_dialogo.png","Panel 3  •  DEVELOPMENT","Past verbs: saw, did not turn on, checked","ORAL: Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring."),
 ("panel4_dialogo.png","Panel 4  •  DEVELOPMENT","Past verbs: came, told, felt (Mr. Olazaran)","ORAL: After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous."),
 ("panel5_dialogo.png","Panel 5  •  DEVELOPMENT","Past verbs: hurried, fixed, appeared, worked","ORAL: Later, we hurried to finish, but when we fixed one fault, another one appeared. We worked together and we did not give up."),
 ("panel6_dialogo.png","Panel 6  •  ENDING","Past verbs: finished, presented, worked, felt","ORAL: Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy. Thank you!"),
]
for img,h,verbs,oral in comic:
    s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,f"{h}  •  What we were, we share")
    s.shapes.add_picture(os.path.join(ASSETS,img),Inches(2.2),Inches(0.85),Inches(8.9),Inches(6.25))
    txt(s,0.5,7.05,12.3,0.35,verbs,12,italic=True,color=BLUE,align=PP_ALIGN.CENTER)
    notes(s,oral)

# Reflexión mejorada (Excelente: qué pasó, por qué importante, qué aprendí, emociones, consecuencias, interpretación)
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"My reflection  •  Reflection (10%)")
txt(s,0.7,0.95,11.9,0.5,"What happened, why it was important, and what I learned",26,bold=True)
box=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(1.55),Inches(11.9),Inches(4.3))
box.fill.solid(); box.fill.fore_color.rgb=RGBColor(0xF7,0xF7,0xF7); box.line.color.rgb=BLACK; box.line.width=Pt(1.5)
txt(s,1.0,1.7,11.3,4.0,
    "What happened: The screen did not turn on because of an error in the wiring. We fixed it ten minutes before the exhibition and we presented our smart parking.\n"
    "Why it was important: We learned to work under pressure and to check our work carefully, with time against us.\n"
    "What I learned: When we have a problem, we can fix it if we work together, we stay calm, and we do not give up.\n"
    "How I felt: At first I felt nervous and worried. In the middle I felt stressed. At the end I felt proud and happy.\n"
    "Consequence: Our project worked very well and many people saw it. I will never forget this day.",
    16)
notes(s,"ORAL reflection: What happened was the screen did not turn on. It was important because we learned to work under pressure. I learned to stay calm and work together. At first I felt nervous, at the end I felt proud. Thank you!")

# Feedback / retroalimentación (clave para Excelente en 4 indicadores)
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"Feedback we received  •  Retroalimentación")
txt(s,0.7,0.95,11.9,0.5,"How we improved: from first version to final version",26,bold=True)
# dos cajas
b1=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(1.6),Inches(5.9),Inches(3.8))
b1.fill.solid(); b1.fill.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF); b1.line.color.rgb=BLACK
txt(s,1.0,1.8,5.3,3.4,"First version (practice):\n• We repeated 'and' many times\n• We forgot connectors\n• Some past verbs were wrong\n• The story was not in order",16)
b2=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(6.9),Inches(1.6),Inches(5.7),Inches(3.8))
b2.fill.solid(); b2.fill.fore_color.rgb=RGBColor(0xE8,0xF5,0xE9); b2.line.color.rgb=BLACK
txt(s,7.2,1.8,5.1,3.4,"Final version (with feedback):\n• We added: First, Then, After that, Later, Finally\n• We corrected: had, made, saw, felt, came, won...\n• We organized: Beginning → Development → Ending\n• We practiced the oral narration",16)
txt(s,0.7,5.7,11.9,1.2,"Team roles:  [Nombre 1] drew panels 1-2  •  [Nombre 2] wrote the text  •  [Nombre 3] presented and checked verbs. We listened to each other and we corrected errors together.",15,italic=True,color=GRAY)
notes(s,"ORAL: In our first version we forgot connectors. With feedback from our teacher and classmates, we corrected them. This is our final version. Thank you!")


# Rubric self-check
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"How our comic meets the rubric  •  Autoevaluación")
txt(s,0.7,0.9,11.9,0.5,"We checked our work with the rubric WWWS-00",24,bold=True)
rows=[
 ("Language use (20%)","Past simple + irregular verbs (had, made, saw, came, told, felt, did not give up) + connectors (First, Then, After that, Later, Finally)"),
 ("Interaction (25%)","Team dialogue panels 1-6, teacher-student talk in panel 4, feedback slide, team roles"),
 ("Oral production (25%)","One oral script per panel in the speaker notes; clear sequence and connectors"),
 ("Comic (20%)","6 numbered panels, narration box + speech bubbles, beginning / development / ending"),
 ("Reflection (10%)","Slide 8: what happened, why it was important, what I learned, emotions, consequence"),
]
y=1.55
for name,desc in rows:
    b=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(y),Inches(2.5),Inches(0.85))
    b.fill.solid(); b.fill.fore_color.rgb=RGBColor(0xE8,0xF5,0xE9); b.line.color.rgb=BLACK
    txt(s,0.85,y+0.15,2.2,0.6,name,12,bold=True,color=GREEN)
    txt(s,3.35,y+0.2,9.2,0.7,desc,12)
    y+=0.93
notes(s,"ORAL: This slide shows how our comic meets every part of the rubric: language, interaction, oral production, the comic itself and the reflection. Thank you!")

# Vocabulario final
s=prs.slides.add_slide(prs.slide_layouts[6]); bg(s); hdr(s,"The end  •  Thank you for reading our comic")
txt(s,0.7,1.0,11.9,0.6,"Words we used",26,bold=True)
b1=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(0.7),Inches(1.7),Inches(5.9),Inches(3.4))
b1.fill.solid(); b1.fill.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF); b1.line.color.rgb=BLACK
txt(s,1.0,1.9,5.3,3.0,"Irregular past verbs:\n• have → had\n• make → made\n• see → saw\n• feel → felt\n• think → thought\n• come → came\n• lose → lost\n• learn → learned",16)
b2=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(6.9),Inches(1.7),Inches(5.7),Inches(3.4))
b2.fill.solid(); b2.fill.fore_color.rgb=RGBColor(0xFF,0xFF,0xFF); b2.line.color.rgb=BLACK
txt(s,7.2,1.9,5.1,3.0,"Narrative connectors:\n• First\n• Then\n• Suddenly\n• After that\n• Later\n• Finally",16)
txt(s,0.7,5.4,11.9,1.4,"This comic tells a real school experience with beginning, development and ending, in past simple, with connectors and teamwork. Thank you!",15,italic=True,color=GRAY)
notes(s,"ORAL closing: These are the irregular verbs and connectors we used. Thank you for your attention!")

prs.save(OUT)
print(f"Guardado: {OUT} con {len(prs.slides)} diapositivas")
