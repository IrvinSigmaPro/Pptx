from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Frame
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT_ESSAY=ROOT/'Ensayo_Divulgacion_Restauracion_Rios.pdf'
OUT_POSTER=ROOT/'Infografia_Tecnologia_Restauracion_Rios.pdf'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV',FONT)); pdfmetrics.registerFont(TTFont('DVB',BOLD))
NAVY=HexColor('#123044'); BLUE=HexColor('#147D9A'); AQUA=HexColor('#55C6C4'); PALE=HexColor('#EAF6F5')
GREEN=HexColor('#287A5B'); YELLOW=HexColor('#F2B84B'); CORAL=HexColor('#E87558'); INK=HexColor('#243744'); MUTED=HexColor('#54707E')
PAGE_W,PAGE_H=letter

def para(c, text, x, top, w, style):
    p=Paragraph(text,style); ww,hh=p.wrap(w,1000); p.drawOn(c,x,top-hh); return top-hh

def rounded(c,x,y,w,h,fill,stroke=None,r=12):
    c.setFillColor(fill); c.setStrokeColor(stroke or fill); c.roundRect(x,y,w,h,r,fill=1,stroke=bool(stroke))

# ---------------- One-page popular-science essay ----------------
# Fresh river-and-riparian palette, scoped to the essay only.
ESSAY_DEEP=HexColor('#145362'); ESSAY_TEAL=HexColor('#137C82')
ESSAY_MINT=HexColor('#79D2BD'); ESSAY_PALE=HexColor('#EAF5F0')
ESSAY_LINE=HexColor('#C9E1DA')

def essay_heading(c,text,x,top,w,style):
    c.setFillColor(ESSAY_MINT); c.roundRect(x,top-10,3.2,8,1.5,fill=1,stroke=0)
    return para(c,text,x+7,top,w-7,style)

c=canvas.Canvas(str(OUT_ESSAY),pagesize=letter)
c.setTitle('Restaurar ríos: ciencia, tecnología y normas para recuperar el agua')
c.setAuthor('Material escolar de divulgación científica')
c.setFillColor(ESSAY_DEEP); c.rect(0,PAGE_H-111,PAGE_W,111,fill=1,stroke=0)
c.setFillColor(ESSAY_MINT); c.rect(0,PAGE_H-5,PAGE_W,5,fill=1,stroke=0)
c.setFillColor(ESSAY_MINT); c.roundRect(38,PAGE_H-37,116,18,9,fill=1,stroke=0)
c.setFont('DVB',8); c.setFillColor(ESSAY_DEEP); c.drawCentredString(96,PAGE_H-31,'DIVULGACIÓN CIENTÍFICA')
c.setFont('DVB',18); c.setFillColor(white)
c.drawString(38,PAGE_H-66,'Restaurar ríos:')
c.drawString(38,PAGE_H-90,'tecnología y normas para recuperar el agua')
c.setFont('DV',8.5); c.setFillColor(HexColor('#D5E8ED'))
c.drawRightString(PAGE_W-38,PAGE_H-105,'Elaboración: 16 de diciembre de 2026  |  Autor(a): __________________')

x=42; w=PAGE_W-84; y=PAGE_H-128
# Abstract band with a river photograph, keeping the original one-page essay text intact.
rounded(c,x,y-65,w,59,ESSAY_PALE,ESSAY_LINE,9)
c.setFillColor(ESSAY_TEAL); c.setFont('DVB',8.5); c.drawString(x+11,y-21,'ABSTRACT / RESUMEN')
style_abs=ParagraphStyle('abs',fontName='DV',fontSize=7.5,leading=9.0,textColor=INK)
para(c,'La contaminación de arroyos por aguas residuales, basura y pérdida de vegetación ribereña puede reducir la calidad del agua y debilitar los ecosistemas. Este artículo explica cómo el tratamiento, el monitoreo y la restauración de riberas se relacionan con normas mexicanas vigentes. La tecnología ayuda a prevenir y medir impactos, pero requiere operación, vigilancia y participación comunitaria.',x+11,y-25,w-124,style_abs)
photo_x=x+w-105; photo_y=y-62; photo_w=94; photo_h=52
c.drawImage(str(ROOT/'build/river_restoration_photo.jpg'),photo_x,photo_y,width=photo_w,height=photo_h,mask='auto')
c.setStrokeColor(ESSAY_TEAL); c.setLineWidth(1.1); c.roundRect(photo_x,photo_y,photo_w,photo_h,7,fill=0,stroke=1)
y=y-75

# Main text in compact columns
colgap=17; colw=(w-colgap)/2; leftx=x; rightx=x+colw+colgap; top=y
style_h=ParagraphStyle('h',fontName='DVB',fontSize=10.1,leading=12,textColor=ESSAY_TEAL,spaceAfter=4)
style_body=ParagraphStyle('body',fontName='DV',fontSize=8.25,leading=11.2,textColor=INK,spaceAfter=5)
style_small=ParagraphStyle('small',fontName='DV',fontSize=6.7,leading=8.3,textColor=MUTED)
style_bib=ParagraphStyle('bib',fontName='DV',fontSize=6.1,leading=7.2,textColor=INK)

left=top
left=essay_heading(c,'¿Por qué se deteriora un arroyo?',leftx,left,colw,style_h)-2
left=para(c,'Cuando drenajes domésticos o de talleres llegan sin tratamiento a un cauce, pueden transportar materia orgánica, microorganismos y otras sustancias. La basura y los plásticos obstruyen el flujo; la tala de la vegetación ribereña deja el suelo expuesto a la erosión y elimina refugios para la fauna. El resultado puede ser agua de menor calidad, pérdida de hábitat y riesgos para la salud. Para confirmar un problema local se necesitan muestreos; el aspecto u olor del agua, por sí solos, no identifican todos los contaminantes.',leftx,left,colw,style_body)-3
left=essay_heading(c,'¿Qué dicen las normas?',leftx,left,colw,style_h)-2
left=para(c,'La <b>Ley General de Aguas</b>, publicada en el Diario Oficial de la Federación (DOF) el 11 de diciembre de 2025, reconoce el acceso, saneamiento y uso sustentable del agua como asuntos de interés público y distribuye responsabilidades entre Federación, estados y municipios. La reforma de la Ley de Aguas Nacionales forma parte del mismo decreto. En la práctica, esto conecta el derecho al agua con servicios de saneamiento y gestión coordinada.',leftx,left,colw,style_body)-2
left=para(c,'La <b>NOM-001-SEMARNAT-2021</b> fija límites permisibles para contaminantes en descargas de aguas residuales hacia cuerpos receptores propiedad de la nación. Tratar y analizar el agua antes de descargarla ayuda a reducir la carga contaminante y verificar el cumplimiento. Dos lecturas de divulgación complementan el tema: SEMARNAT explica la actualización de parámetros y vigilancia; el Colegio de Ingenieros Civiles de México discute el reto de convertir los límites y costos de cumplimiento en saneamiento efectivo. Como esos textos son de 2022, aquí se contrastan con el decreto de 2025 y el texto oficial de la NOM. Las normas son un piso de protección: no sustituyen la restauración del cauce ni la prevención de basura y erosión.',leftx,left,colw,style_body)-5

right=top
right=essay_heading(c,'De la regla a la recuperación',rightx,right,colw,style_h)-2
right=para(c,'La tecnología puede apoyar tres etapas: (1) <b>prevenir</b>, separando residuos y evitando conexiones de drenaje incorrectas; (2) <b>tratar</b>, mediante plantas de tratamiento, humedales construidos o filtros adecuados al tipo de descarga; y (3) <b>verificar</b>, con muestreo periódico y análisis de parámetros como demanda química de oxígeno, sólidos, nutrientes o indicadores microbiológicos, según el objetivo y la norma aplicable. Sensores de campo ayudan a observar cambios de temperatura, pH o turbidez, pero no reemplazan el análisis de laboratorio requerido para evaluar contaminantes específicos.',rightx,right,colw,style_body)-3
right=essay_heading(c,'Esquema de intervención',rightx,right,colw,style_h)-2
# Compact arrow sequence
box_y=right-42; bw=(colw-16)/3
labels=[('DESCARGA','identificar'),('TRATAMIENTO','retener y depurar'),('MUESTREO','comprobar')]
colors=[CORAL,BLUE,GREEN]
for i,(title,sub) in enumerate(labels):
    bx=rightx+i*(bw+8)
    rounded(c,bx,box_y,bw,34,colors[i],None,7)
    c.setFillColor(white); c.setFont('DVB',6.7); c.drawCentredString(bx+bw/2,box_y+21,title)
    c.setFont('DV',5.9); c.drawCentredString(bx+bw/2,box_y+10,sub)
    if i<2:
        c.setStrokeColor(YELLOW); c.setLineWidth(1.8); c.line(bx+bw+1,box_y+17,bx+bw+7,box_y+17)
right=box_y-12
right=essay_heading(c,'La restauración también requiere',rightx,right,colw,style_h)-2
right=para(c,'reforestar riberas con especies nativas, controlar la erosión, reducir agroquímicos y mantener jornadas de limpieza. Para arroyos locales, conviene priorizar los puntos de descarga y acumulación de residuos, registrar observaciones y compartir resultados con el organismo operador y las autoridades competentes. Las soluciones deben adaptarse al caudal, al terreno y a los análisis; instalar un filtro sin mantenimiento no garantiza agua limpia.',rightx,right,colw,style_body)-2
right=essay_heading(c,'Conclusión',rightx,right,colw,style_h)-2
right=para(c,'La prevención funciona mejor que limpiar un río ya contaminado. Las leyes establecen obligaciones y parámetros; la ciencia identifica riesgos, y la tecnología permite tratar y vigilar. La recuperación será más duradera si gobierno, comunidad y usuarios reducen las descargas, protegen la vegetación y evalúan periódicamente la calidad del agua.',rightx,right,colw,style_body)-3

# Subtle column divider and references across full width along bottom
foot_y=53
c.setStrokeColor(ESSAY_LINE); c.setLineWidth(.7)
cx=leftx+colw+colgap/2
c.line(cx,top+4,cx,foot_y+68)
c.setStrokeColor(HexColor('#D8E5E9')); c.setLineWidth(.7); c.line(x,foot_y+63,PAGE_W-x,foot_y+63)
c.setFillColor(ESSAY_DEEP); c.setFont('DVB',7.4); c.drawString(x,foot_y+51,'DOS LECTURAS DE DIVULGACIÓN + FUENTES OFICIALES')
refs=(
'<b>1.</b> SEMARNAT. (11 mar. 2022). “Se publica NOM-001-SEMARNAT-2021…” '
'<link href="https://www.gob.mx/semarnat/prensa/se-publica-nom-001-semarnat-2021-que-establece-limites-de-contaminantes-en-descargas-de-aguas-residuales" color="#147D9A">Comunicado de divulgación</link>. '
'<b>2.</b> Colegio de Ingenieros Civiles de México. (30 ene. 2022). “La calidad de las aguas tratadas en México”. '
'<link href="https://www.eluniversal.com.mx/opinion/colegio-de-ingenieros-civiles-de-mexico/la-calidad-de-las-aguas-tratadas-en-mexico/" color="#147D9A">Análisis</link>.<br/>'
'<b>3.</b> DOF. (11 dic. 2025). Decreto por el que se expide la Ley General de Aguas y se reforma la Ley de Aguas Nacionales. '
'<link href="https://dof.gob.mx/nota_detalle.php?codigo=5775799&amp;fecha=11%2F12%2F2025" color="#147D9A">Texto oficial</link>. '
'<b>4.</b> SEMARNAT. NOM-001-SEMARNAT-2021, publicada en DOF el 11 mar. 2022. '
'<link href="https://dof.gob.mx/normasOficiales/9041/semarnat/semarnat.html" color="#147D9A">Texto oficial</link>.'
)
para(c,refs,x,foot_y+43,w,style_bib)
c.setFillColor(MUTED); c.setFont('DV',6.5); c.drawRightString(PAGE_W-x,28,'Artículo de divulgación escolar · Enfoque: ríos y arroyos locales')
c.save()

# ---------------- One-page digital infographic poster ----------------
c=canvas.Canvas(str(OUT_POSTER),pagesize=letter)
c.setTitle('Tecnología para restaurar ríos y arroyos')
c.setAuthor('Material escolar de divulgación ambiental')
# Deep blue backdrop and layered water waves
c.setFillColor(NAVY); c.rect(0,0,PAGE_W,PAGE_H,fill=1,stroke=0)
c.setFillColor(HexColor('#16445A')); p=c.beginPath(); p.moveTo(0,0); p.lineTo(PAGE_W,0); p.lineTo(PAGE_W,115); p.curveTo(430,155,230,70,0,130); p.close(); c.drawPath(p,fill=1,stroke=0)
c.setFillColor(HexColor('#1B5365')); p=c.beginPath(); p.moveTo(0,0); p.lineTo(PAGE_W,0); p.lineTo(PAGE_W,78); p.curveTo(520,110,260,48,0,92); p.close(); c.drawPath(p,fill=1,stroke=0)
# Header
c.setFillColor(AQUA); c.setFont('DVB',9); c.drawString(42,PAGE_H-45,'AGUA LIMPIA · ECOSISTEMAS VIVOS')
c.setFillColor(white); c.setFont('DVB',24); c.drawString(42,PAGE_H-81,'TECNOLOGÍA QUE')
c.drawString(42,PAGE_H-110,'RESTAURA NUESTROS RÍOS')
c.setFillColor(HexColor('#C6E6EB')); c.setFont('DV',10.1)
c.drawString(42,PAGE_H-133,'Del drenaje contaminante a un arroyo más sano: tres pasos que sí se conectan.')

# river-drop illustration icon center: concentric simple water drop
cx=PAGE_W-92; cy=PAGE_H-87
c.setFillColor(AQUA); p=c.beginPath(); p.moveTo(cx,cy+29); p.curveTo(cx-8,cy+14,cx-22,cy-2,cx-18,cy-15); p.curveTo(cx-14,cy-35,cx+14,cy-35,cx+18,cy-15); p.curveTo(cx+22,cy-2,cx+8,cy+14,cx,cy+29); p.close(); c.drawPath(p,fill=1,stroke=0)
c.setFillColor(NAVY); c.setFont('DVB',12); c.drawCentredString(cx,cy-11,'H₂O')

# Main callout
rounded(c,40,PAGE_H-207,PAGE_W-80,43,HexColor('#E7F6F3'),None,12)
c.setFillColor(NAVY); c.setFont('DVB',10); c.drawString(57,PAGE_H-183,'PROBLEMA:')
c.setFont('DV',9.2); c.drawString(132,PAGE_H-183,'aguas residuales, basura y pérdida de vegetación ribereña')
c.setFillColor(MUTED); c.setFont('DV',7.6); c.drawString(57,PAGE_H-197,'Efectos: contaminación, erosión, menos hábitat y menor disponibilidad de agua segura.')

# Three horizontal vertical cards
cards_y=PAGE_H-286; card_h=206; gap=12; card_w=(PAGE_W-80-2*gap)/3
cards=[
 ('01','DETECTAR','Sensores de campo','Medidores de pH, temperatura, oxígeno disuelto y turbidez ayudan a ubicar cambios y priorizar muestreos.','OJO: el laboratorio identifica contaminantes que el sensor no mide.',BLUE),
 ('02','TRATAR','Aguas residuales','Plantas de tratamiento y humedales construidos pueden reducir sólidos y materia orgánica si se diseñan para el caudal y reciben mantenimiento.','No descargar sin tratamiento ni verificación.',GREEN),
 ('03','RESTAURAR','Riberas vivas','Reforestar con plantas nativas, estabilizar orillas y crear franjas vegetadas ayuda a disminuir erosión y recuperar refugios.','Complementar con menos agroquímicos y cero tiraderos.',CORAL),
]
for i,(num,kicker,title,body,note,col) in enumerate(cards):
    bx=40+i*(card_w+gap); by=cards_y-card_h
    rounded(c,bx,by,card_w,card_h,white,None,13)
    c.setFillColor(col); c.roundRect(bx,by+card_h-39,card_w,39,13,fill=1,stroke=0); c.rect(bx,by+card_h-39,card_w,13,fill=1,stroke=0)
    c.setFillColor(white); c.setFont('DVB',9); c.drawString(bx+13,by+card_h-24,num+'  '+kicker)
    # simple vector icon per card
    icx=bx+card_w/2; icy=by+card_h-67
    c.setStrokeColor(col); c.setFillColor(Color(col.red,col.green,col.blue,alpha=.12)); c.setLineWidth(2)
    if i==0:
        c.circle(icx,icy,14,fill=1,stroke=1); c.line(icx,icy+24,icx,icy+16); c.line(icx-22,icy,icx-16,icy); c.line(icx+16,icy,icx+22,icy); c.circle(icx,icy,4,fill=0,stroke=1)
    elif i==1:
        c.roundRect(icx-20,icy-11,40,24,6,fill=0,stroke=1); c.line(icx-15,icy-4,icx+15,icy-4); c.line(icx-8,icy+1,icx-8,icy+10); c.line(icx+4,icy+1,icx+4,icy+10)
    else:
        c.line(icx,icy-17,icx,icy+17); c.line(icx,icy+5,icx-13,icy+17); c.line(icx,icy+8,icx+13,icy+19); c.line(icx,icy-17,icx-9,icy-24); c.line(icx,icy-17,icx+9,icy-24)
    c.setFillColor(NAVY); c.setFont('DVB',11); c.drawCentredString(icx,by+card_h-101,title)
    st=ParagraphStyle('card',fontName='DV',fontSize=7.5,leading=10,textColor=INK,alignment=TA_CENTER)
    para(c,body,bx+12,by+card_h-110,card_w-24,st)
    c.setFillColor(Color(col.red,col.green,col.blue,alpha=.12)); c.roundRect(bx+10,by+13,card_w-20,30,7,fill=1,stroke=0)
    ns=ParagraphStyle('note',fontName='DVB',fontSize=6.4,leading=8,textColor=col,alignment=TA_CENTER)
    para(c,note,bx+14,by+37,card_w-28,ns)

# bottom practical plan, normativity panel
base_y=151
rounded(c,40,base_y,PAGE_W-80,68,HexColor('#E7F6F3'),None,12)
c.setFillColor(NAVY); c.setFont('DVB',9.4); c.drawString(56,base_y+49,'PLAN LOCAL EN 4 ACCIONES')
steps=[('1','Reporta la descarga o tiradero.'),('2','Muestrea y registra el sitio.'),('3','Trata y verifica el efluente.'),('4','Reforesta y da seguimiento.')]
for i,(n,t) in enumerate(steps):
    xx=56+i*130
    c.setFillColor(BLUE if i<3 else GREEN); c.circle(xx+7,base_y+27,8,fill=1,stroke=0)
    c.setFillColor(white); c.setFont('DVB',7); c.drawCentredString(xx+7,base_y+24.5,n)
    c.setFillColor(INK); c.setFont('DV',6.5); c.drawString(xx+19,base_y+25,t)

# Source and legal footer
c.setFillColor(white); c.setFont('DVB',7.7); c.drawString(42,136,'MARCO NORMATIVO MEXICANO')
c.setFillColor(HexColor('#C6E6EB')); c.setFont('DV',6.8)
c.drawString(42,123,'Ley General de Aguas (DOF, 11 dic. 2025) · NOM-001-SEMARNAT-2021 (descargas a cuerpos receptores nacionales)')
c.drawString(42,111,'La NOM fija límites permisibles; el tratamiento y monitoreo deben ajustarse al tipo de descarga y a la norma aplicable.')
c.setFillColor(AQUA); c.setFont('DVB',7.2); c.drawRightString(PAGE_W-42,94,'PROTEGER EL AGUA ES RESTAURAR EL ECOSISTEMA')
c.save()

# Apply the supplied sustainable-development template after generating the essay.
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'create_infografia_plantilla_usuario.py'),run_name='__main__')
print(OUT_ESSAY)
