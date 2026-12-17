"""Build an expanded, one-page A3 infographic aligned with the local-river Ishikawa diagram."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Infografia_Tecnologia_Restauracion_Rios.pdf'
W,H=A3
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV',FONT)); pdfmetrics.registerFont(TTFont('DVB',BOLD))
NAVY=HexColor('#12344A'); INK=HexColor('#263B48'); MUTED=HexColor('#59717A')
BLUE=HexColor('#177F9A'); TEAL=HexColor('#38A9A4'); GREEN=HexColor('#39845F')
CORAL=HexColor('#E46E54'); GOLD=HexColor('#E9B44C'); PALE=HexColor('#F4F8F6')
SKY=HexColor('#E4F3F5'); MINT=HexColor('#EAF4EA'); PEACH=HexColor('#FFF0E8'); CREAM=HexColor('#FFF8E8')
M=38; CW=W-2*M

def para(c, text, x, top, w, style):
    p=Paragraph(text,style); ww,hh=p.wrap(w,1000); p.drawOn(c,x,top-hh); return top-hh

def panel(c,x,y,w,h,fill=white,stroke=None,r=12):
    c.setFillColor(fill); c.setStrokeColor(stroke or fill); c.roundRect(x,y,w,h,r,fill=1,stroke=bool(stroke))

def section_card(c,x,y,w,h,title,body,accent,fill=white,body_size=8.6,body_leading=12.0):
    panel(c,x,y,w,h,fill,HexColor('#D8E5E7'),11)
    c.setFillColor(accent); c.roundRect(x,y+h-31,w,31,11,fill=1,stroke=0)
    c.rect(x,y+h-31,w,11,fill=1,stroke=0)
    c.setFillColor(white); c.setFont('DVB',10); c.drawString(x+12,y+h-21,title)
    st=ParagraphStyle('cardbody',fontName='DV',fontSize=body_size,leading=body_leading,textColor=INK)
    para(c,body,x+12,y+h-43,w-24,st)

def pill(c,x,y,text,fill,txt=white,size=7.5,pad=8):
    w=pdfmetrics.stringWidth(text,'DVB',size)+pad*2
    c.setFillColor(fill); c.roundRect(x,y,w,20,10,fill=1,stroke=0)
    c.setFillColor(txt); c.setFont('DVB',size); c.drawCentredString(x+w/2,y+6,text)
    return w

c=canvas.Canvas(str(OUT),pagesize=A3)
c.setTitle('Tecnología para restaurar ríos y arroyos locales')
c.setAuthor('Infografía escolar de divulgación ambiental')
c.setFillColor(PALE); c.rect(0,0,W,H,fill=1,stroke=0)
# Editorial-style header inspired by the supplied modular infographic examples.
c.setFillColor(NAVY); c.rect(0,H-136,W,136,fill=1,stroke=0)
c.setFillColor(TEAL); c.setFont('DVB',9.2); c.drawString(M,H-30,'AGUA LIMPIA  ·  ECOSISTEMAS VIVOS  ·  GUÍA VISUAL')
c.setFillColor(white); c.setFont('DVB',24); c.drawString(M,H-64,'TECNOLOGÍA PARA RESTAURAR')
c.drawString(M,H-94,'RÍOS Y ARROYOS LOCALES')
c.setFillColor(HexColor('#D4E9EC')); c.setFont('DV',9.2)
c.drawString(M,H-116,'Del control de descargas a la recuperación del ecosistema: ciencia, soluciones y normas mexicanas.')
# Water-drop mark, built as vector art.
dx=W-M-35; dy=H-65
c.setFillColor(TEAL); p=c.beginPath(); p.moveTo(dx,dy+25); p.curveTo(dx-12,dy+7,dx-21,dy-5,dx-18,dy-17); p.curveTo(dx-14,dy-35,dx+14,dy-35,dx+18,dy-17); p.curveTo(dx+21,dy-5,dx+12,dy+7,dx,dy+25); p.close(); c.drawPath(p,fill=1,stroke=0)
c.setFillColor(NAVY); c.setFont('DVB',8.5); c.drawCentredString(dx,dy-12,'AGUA')

# Central problem statement.
problem_y=H-197
panel(c,M,problem_y,CW,50,SKY,None,12)
c.setFillColor(BLUE); c.setFont('DVB',9); c.drawString(M+14,problem_y+31,'PROBLEMÁTICA DEL DIAGRAMA 2')
c.setFillColor(NAVY); c.setFont('DVB',12); c.drawString(M+14,problem_y+13,'Contaminación y escasez de agua por descargas, residuos y pérdida de vegetación ribereña.')

# Causes and effects row.
row_y=H-351; gap=14; half=(CW-gap)/2
section_card(c,M,row_y,half,139,'¿QUÉ ORIGINA EL DETERIORO?',
 '<b>AGUAS RESIDUALES.</b> Drenajes domésticos y talleres descargan sin tratamiento suficiente.<br/>'
 '<b>BASURA Y PLÁSTICOS.</b> Residuos tirados en calles y barrancas son arrastrados al cauce.<br/>'
 '<b>TALA Y ACTIVIDAD RURAL.</b> Pérdida de vegetación, agroquímicos y sobrepastoreo degradan las riberas.',BLUE,white,8.8,13.2)
section_card(c,M+half+gap,row_y,half,139,'¿QUÉ EFECTOS PRODUCE?',
 '<b>AGUA DE MENOR CALIDAD.</b> Aumentan riesgos sanitarios y se limita su uso seguro.<br/>'
 '<b>CAUCE Y FAUNA AFECTADOS.</b> Residuos obstruyen el flujo; contaminación daña organismos y hábitats.<br/>'
 '<b>RIBERAS MÁS FRÁGILES.</b> Erosión, menor infiltración, pérdida de sombra y menor recarga local.',CORAL,white,8.8,13.2)

# Technology flow with four visual cards.
tech_title_y=H-380
c.setFillColor(NAVY); c.setFont('DVB',13); c.drawString(M,tech_title_y,'TECNOLOGÍA APLICADA: CUATRO PASOS QUE SE COMPLEMENTAN')
c.setFillColor(MUTED); c.setFont('DV',8.5); c.drawRightString(W-M,tech_title_y,'Prevenir → tratar → comprobar → restaurar')
tech_y=H-574; card_gap=11; tech_w=(CW-3*card_gap)/4; tech_h=177
tech=[
 ('01  DETECTAR','Mapear descargas y puntos de basura. Usar sensores calibrados para observar pH, temperatura, turbidez y oxígeno disuelto. Registrar hora, lluvia, ubicación y cambios visibles.','Monitoreo de campo',BLUE,SKY),
 ('02  PREVENIR','Separar drenaje sanitario y pluvial donde corresponda; reparar fugas y conexiones erróneas; instalar trampas de sólidos o grasas en el punto adecuado. Retirar residuos antes de que lleguen al cauce.','Control en la fuente',TEAL,HexColor('#E7F5F2')),
 ('03  TRATAR','Combinar procesos según el agua: rejillas y sedimentación para sólidos; tratamiento biológico para materia orgánica; desinfección cuando se requiera. Humedales construidos pueden ser opción si el sitio, caudal y mantenimiento lo permiten.','Saneamiento',GREEN,MINT),
 ('04  VERIFICAR','Tomar muestras antes y después del tratamiento; analizar en laboratorio parámetros requeridos por la descarga y la norma aplicable. Publicar resultados, corregir fallas y evaluar opciones de reúso seguro.','Muestreo y seguimiento',CORAL,PEACH),
]
for i,(title,body,tag,col,fill) in enumerate(tech):
    xx=M+i*(tech_w+card_gap)
    section_card(c,xx,tech_y,tech_w,tech_h,title,body,col,white,8.2,11.3)
    pill(c,xx+12,tech_y+9,tag,fill,col,7.0,8)
    # simple unique pictogram, no stock art needed
    ix=xx+tech_w-22; iy=tech_y+tech_h-15
    c.setStrokeColor(col); c.setLineWidth(1.7)
    if i==0:
        c.circle(ix,iy,7,stroke=1,fill=0); c.line(ix,iy+10,ix,iy+14); c.line(ix-10,iy,ix-14,iy); c.line(ix+10,iy,ix+14,iy); c.circle(ix,iy,2.5,stroke=1,fill=0)
    elif i==1:
        c.line(ix-12,iy-7,ix+12,iy-7); c.line(ix-9,iy-2,ix-9,iy+11); c.line(ix,iy-2,ix,iy+11); c.line(ix+9,iy-2,ix+9,iy+11); c.line(ix-15,iy+13,ix+15,iy+13)
    elif i==2:
        c.arc(ix-13,iy-8,ix+13,iy+12,0,180); c.line(ix-13,iy+5,ix-13,iy-10); c.line(ix+13,iy+5,ix+13,iy-10); c.line(ix-13,iy-10,ix+13,iy-10)
    else:
        c.circle(ix,iy,12,stroke=1,fill=0); c.line(ix,iy,ix,iy+8); c.line(ix,iy,ix+7,iy-4)

# Water-quality measurement mini-table, plus important limitation.
measure_y=H-749; c.setFillColor(NAVY); c.setFont('DVB',13); c.drawString(M,measure_y+153,'¿QUÉ SE MIDE Y QUÉ NOS DICE?')
left_w=CW*0.64; right_w=CW-left_w-13
panel(c,M,measure_y,left_w,139,white,HexColor('#D8E5E7'),11)
# table header
c.setFillColor(BLUE); c.roundRect(M,measure_y+108,left_w,31,10,fill=1,stroke=0); c.rect(M,measure_y+108,left_w,11,fill=1,stroke=0)
c.setFillColor(white); c.setFont('DVB',8.2); c.drawString(M+12,measure_y+120,'INDICADOR / MÉTODO'); c.drawString(M+211,measure_y+120,'¿PARA QUÉ SIRVE?')
rows=[
 ('pH y temperatura','Cambios que pueden afectar procesos y vida acuática.'),
 ('Turbidez y oxígeno disuelto','Señales de partículas y condiciones para organismos.'),
 ('DQO / COT, color, toxicidad','Análisis de laboratorio seleccionados según descarga y norma.'),
 ('Muestreo repetido','Compara sitios y fechas; revela tendencias, no una sola foto.'),
]
ystart=measure_y+91
for j,(a,b) in enumerate(rows):
    yy=ystart-j*21
    if j%2==0:
        c.setFillColor(HexColor('#F1F7F6')); c.rect(M+1,yy-5,left_w-2,20,fill=1,stroke=0)
    c.setFillColor(NAVY); c.setFont('DVB',7.6); c.drawString(M+12,yy+1,a)
    c.setFillColor(INK); c.setFont('DV',7.2); c.drawString(M+211,yy+1,b)
panel(c,M+left_w+13,measure_y,right_w,139,CREAM,HexColor('#F1D997'),11)
c.setFillColor(HexColor('#8B6311')); c.setFont('DVB',9); c.drawString(M+left_w+26,measure_y+117,'IMPORTANTE')
st=ParagraphStyle('caution',fontName='DV',fontSize=8.2,leading=11.4,textColor=INK)
para(c,'Un sensor portátil es una <b>alerta</b>, no prueba por sí solo que el agua sea segura o que una descarga cumpla la NOM. Para decisiones legales o sanitarias se requiere muestreo correcto y análisis según el parámetro aplicable.',M+left_w+26,measure_y+104,right_w-26,st)

# Three solution cards explicitly mirror the Ishikawa diagram.
sol_title_y=H-778
c.setFillColor(NAVY); c.setFont('DVB',13); c.drawString(M,sol_title_y,'TRES SOLUCIONES DEL DIAGRAMA 2')
sol_y=H-947; sol_h=151; sol_gap=13; sol_w=(CW-2*sol_gap)/3
solutions=[
 ('1  SANEAMIENTO','Conectar y mantener drenajes; tratar aguas grises y negras antes de descargar; revisar fugas y capacitar sobre mantenimiento. La planta debe dimensionarse al caudal y contar con presupuesto, energía, operador y control de lodos.','Evita que la contaminación llegue al río.',BLUE,SKY),
 ('2  CONTENEDORES Y LIMPIEZA','Poner contenedores donde se acumula basura; separar residuos; retirar plásticos de barrancas; organizar limpiezas seguras y reportar tiraderos. Medir cantidad y tipo de residuos para prevenir nuevos focos.','Corta el flujo de basura hacia el cauce.',CORAL,PEACH),
 ('3  REFORESTACIÓN RIBEREÑA','Plantar especies nativas apropiadas al sitio; proteger la regeneración; conservar una franja vegetada; estabilizar suelo con soluciones naturales y controlar pastoreo y agroquímicos. Revisar supervivencia de plantas y erosión.','Recupera sombra, hábitat y suelo.',GREEN,MINT),
]
for i,(title,body,tag,col,fill) in enumerate(solutions):
    xx=M+i*(sol_w+sol_gap)
    panel(c,xx,sol_y,sol_w,sol_h,white,HexColor('#D8E5E7'),11)
    c.setFillColor(col); c.roundRect(xx,sol_y+sol_h-34,sol_w,34,11,fill=1,stroke=0); c.rect(xx,sol_y+sol_h-34,sol_w,12,fill=1,stroke=0)
    c.setFillColor(white); c.setFont('DVB',9.1); c.drawString(xx+12,sol_y+sol_h-22,title)
    st=ParagraphStyle('sol',fontName='DV',fontSize=7.9,leading=10.8,textColor=INK)
    para(c,body,xx+12,sol_y+sol_h-47,sol_w-24,st)
    panel(c,xx+10,sol_y+8,sol_w-20,27,fill,None,7)
    c.setFillColor(col); c.setFont('DVB',7); c.drawCentredString(xx+sol_w/2,sol_y+18,tag)

# Regulatory framework and community action share a two-column bottom row, following the modular references.
row_y=120; row_h=115; gap=13; col_w=(CW-gap)/2
lx=M; rx=M+col_w+gap
panel(c,lx,row_y,col_w,row_h,NAVY,None,12)
c.setFillColor(TEAL); c.setFont('DVB',9.2); c.drawString(lx+12,row_y+row_h-19,'MARCO NORMATIVO VIGENTE')
laws=[
 'LEY GENERAL DE AGUAS (2025): reconoce el derecho al agua y saneamiento, y promueve uso equitativo y sustentable.',
 'LEY DE AGUAS NACIONALES (reforma 2025): revisar texto vigente para permisos y obligaciones de descarga.',
 'NOM-001-SEMARNAT-2021: límites de contaminantes para descargas a cuerpos receptores nacionales.',
]
for i,line in enumerate(laws):
    yy=row_y+row_h-39-i*22
    c.setFillColor(white); c.setFont('DV',6.5); c.drawString(lx+12,yy,line)

panel(c,rx,row_y,col_w,row_h,HexColor('#E4F3F5'),None,12)
c.setFillColor(NAVY); c.setFont('DVB',9.2); c.drawString(rx+12,row_y+row_h-19,'¿QUÉ PUEDE HACER LA COMUNIDAD?')
actions=[('1','UBICA','Registra lugar, fecha y condiciones visibles.'),('2','REPORTA','Avisa sobre descargas o tiraderos al operador/autoridad.'),('3','PARTICIPA','Limpia con seguridad; no toques agua sospechosa.'),('4','DA SEGUIMIENTO','Compara resultados, residuos y plantas vivas.')]
for i,(n,title,desc) in enumerate(actions):
    yy=row_y+row_h-39-i*18
    color=[BLUE,TEAL,CORAL,GREEN][i]
    c.setFillColor(color); c.circle(rx+19,yy+1,6.5,fill=1,stroke=0)
    c.setFillColor(white); c.setFont('DVB',5.8); c.drawCentredString(rx+19,yy-1,n)
    c.setFillColor(NAVY); c.setFont('DVB',6.8); c.drawString(rx+32,yy-1,title)
    c.setFillColor(INK); c.setFont('DV',6.5); c.drawString(rx+118,yy-1,desc)

# Linked references, authoritative texts and the two public-facing explanatory readings.
c.setFillColor(NAVY); c.setFont('DVB',7.2); c.drawString(M,48,'LECTURAS Y FUENTES · enlaces clicables')
refstyle=ParagraphStyle('refs',fontName='DV',fontSize=6.0,leading=7.1,textColor=MUTED)
refs1=(
'1. SEMARNAT (2022), <link href="https://www.gob.mx/semarnat/prensa/se-publica-nom-001-semarnat-2021-que-establece-limites-de-contaminantes-en-descargas-de-aguas-residuales" color="#177F9A">“Se publica NOM-001-SEMARNAT-2021…”</link>. '
'2. Colegio de Ingenieros Civiles de México (2022), <link href="https://www.eluniversal.com.mx/opinion/colegio-de-ingenieros-civiles-de-mexico/la-calidad-de-las-aguas-tratadas-en-mexico/" color="#177F9A">“La calidad de las aguas tratadas en México”</link>.'
)
refs2=(
'3. DOF (11 dic. 2025), <link href="https://dof.gob.mx/nota_detalle.php?codigo=5775799&amp;fecha=11%2F12%2F2025" color="#177F9A">Ley General de Aguas y reformas a la Ley de Aguas Nacionales</link>. '
'4. SEMARNAT, <link href="https://dof.gob.mx/normasOficiales/9041/semarnat/semarnat.html" color="#177F9A">NOM-001-SEMARNAT-2021, texto oficial</link> (DOF, 11 mar. 2022).'
)
para(c,refs1,M,40,CW/2-7,refstyle); para(c,refs2,M+CW/2+7,40,CW/2-7,refstyle)
c.setFillColor(MUTED); c.setFont('DV',5.6); c.drawRightString(W-M,15,'Diseño escolar informativo · Confirma condiciones del sitio con análisis y autoridades locales.')
c.save()
print(OUT)
