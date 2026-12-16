"""Create a two-page, text-selectable Ishikawa PDF in the selected blue template style."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Ishikawa_Deterioro_Ambiental.pdf'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DejaVu', FONT))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', BOLD))
PW,PH=960,540  # 16:9 landscape, points
COL={
 'ink':HexColor('#203849'),'muted':HexColor('#536A79'),'navy':HexColor('#293B4C'),
 'blue':HexColor('#40598B'),'cyan':HexColor('#8EDAF3'),'cyan2':HexColor('#4BB2D9'),
 'pale':HexColor('#F1F8FC'),'white':HexColor('#FFFFFF'),'border':HexColor('#D6E5EE'),
 'gold':HexColor('#E8AE43'),'branch':HexColor('#5268AC'),'green':HexColor('#298C76'),
}

def wrap(text,font,size,width):
    words=text.split(); lines=[]; current=''
    for word in words:
        trial=(current+' '+word).strip()
        if stringWidth(trial,font,size)<=width or not current:
            current=trial
        else:
            lines.append(current); current=word
    if current: lines.append(current)
    return lines

def draw_header(c,title,subtitle,page):
    c.setFillColor(COL['blue']); c.roundRect(32,485,896,35,12,fill=1,stroke=0)
    c.setFillColor(COL['gold']); c.setLineWidth(1.1); c.line(488,495,914,495)
    c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',16); c.drawString(52,497,title)
    c.setFillColor(COL['muted']); c.setFont('DejaVu-Bold',8.2); c.drawString(35,468,subtitle)
    c.setFillColor(COL['cyan2']); c.setFont('DejaVu-Bold',7); c.drawRightString(925,468,f'ISHIKAWA  ·  {page}/2')

def fit_line(c,text,x,y,maxw,size=8.5,color=None,bold=False):
    font='DejaVu-Bold' if bold else 'DejaVu'
    while size>6 and stringWidth(text,font,size)>maxw: size-=0.2
    c.setFont(font,size); c.setFillColor(color or COL['ink']); c.drawString(x,y,text)
    return size

def draw_card(c,x,y,w,h,title,items,number,color):
    c.setFillColor(COL['white']); c.setStrokeColor(COL['border']); c.setLineWidth(0.8); c.roundRect(x,y,w,h,10,fill=1,stroke=1)
    c.setFillColor(color); c.roundRect(x,y+h-7,w,7,3.5,fill=1,stroke=0)
    c.setFillColor(color); c.circle(x+19,y+h-24,10,fill=1,stroke=0)
    c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',7.3); c.drawCentredString(x+19,y+h-26.7,number)
    fit_line(c,title,x+36,y+h-27,w-47,10.1,COL['ink'],True)
    c.setStrokeColor(COL['border']); c.setLineWidth(0.6); c.line(x+14,y+h-39,x+w-14,y+h-39)
    cursor=y+h-56
    maxw=w-44
    for item in items:
        lines=wrap(item,'DejaVu',8.3,maxw)
        c.setFillColor(color); c.circle(x+18,cursor+2.5,2.2,fill=1,stroke=0)
        c.setFillColor(COL['ink']); c.setFont('DejaVu',8.3)
        for line in lines:
            c.drawString(x+27,cursor,line); cursor-=12
        cursor-=5
    if cursor<y+48:
        raise ValueError(f'Text in solution card {title!r} overlaps its indicator (cursor={cursor:.1f})')
    return cursor

c=canvas.Canvas(str(OUT),pagesize=(PW,PH),pageCompression=1)
c.setTitle('Deterioro ambiental — diagrama de Ishikawa')
c.setAuthor('OpenAI')
c.setSubject('Causas, efectos y propuestas de solución; texto seleccionable')

# Page 1: the selected fishbone template structure, rebuilt with vector lines and live text.
draw_header(c,'DETERIORO AMBIENTAL','Problemática: contaminación y uso excesivo de recursos degradan aire, agua, suelos y ecosistemas; agravan el clima y amenazan salud, biodiversidad y medios de vida.',1)
# Cards: three upper and three lower branches, with generous space for legible text.
causes=[
 ('01','INDUSTRIA Y PRODUCCIÓN', ['Emisiones de fábricas','Vertidos sin tratar','Extracción intensiva de recursos','Procesos poco eficientes'],COL['cyan2']),
 ('02','CONSUMO Y RESIDUOS', ['Compra excesiva','Cultura de usar y tirar','Plásticos desechables','Reciclaje insuficiente'],COL['cyan2']),
 ('03','ENERGÍA Y TRANSPORTE', ['Carbón, petróleo y gas','Tráfico y combustión','Desperdicio de energía','Emisiones de transporte'],COL['cyan2']),
 ('04','AGRICULTURA Y GANADERÍA', ['Tala para cultivos y pastos','Agroquímicos en suelo y agua','Riego excesivo','Metano de la ganadería'],COL['green']),
 ('05','URBANIZACIÓN Y EXTRACCIÓN', ['Expansión urbana sin orden','Minería y tala','Hábitats fragmentados','Suelo impermeabilizado'],COL['green']),
 ('06','GOBERNANZA Y CULTURA', ['Normas poco aplicadas','Fiscalización débil','Educación ambiental limitada','Incentivos contaminantes'],COL['green']),
]
xs=[32,252,472]; cardw=205; cardh=125; topy=329; boty=104
# Connectors are drawn behind cards, in the familiar blue/gold branch style of the selected template.
c.setStrokeColor(COL['branch']); c.setLineWidth(5); c.line(40,278,736,278)
c.setFillColor(COL['branch'])
# Tail cue (left) and branch bones
p=c.beginPath(); p.moveTo(33,247); p.lineTo(61,278); p.lineTo(33,309); p.lineTo(46,278); p.close(); c.setFillColor(COL['branch']); c.drawPath(p,fill=1,stroke=0)
upper_nodes=[(230,278),(450,278),(670,278)]
lower_nodes=[(95,278),(315,278),(535,278)]
upper_ends=[(202,329),(422,329),(642,329)]
lower_ends=[(66,229),(286,229),(506,229)]
for p1,p2 in zip(upper_nodes,upper_ends):
    c.setStrokeColor(COL['gold']); c.setLineWidth(2.2); c.line(*p1,*p2)
    c.setFillColor(COL['gold']); c.circle(p1[0],p1[1],5,fill=1,stroke=0)
for p1,p2 in zip(lower_nodes,lower_ends):
    c.setStrokeColor(COL['gold']); c.setLineWidth(2.2); c.line(*p1,*p2)
    c.setFillColor(COL['gold']); c.circle(p1[0],p1[1],5,fill=1,stroke=0)
# Cause cards and headings
for i,(num,title,items,color) in enumerate(causes):
    x=xs[i%3]; y=topy if i<3 else boty
    c.setFillColor(COL['white']); c.setStrokeColor(COL['border']); c.setLineWidth(0.8); c.roundRect(x,y,cardw,cardh,9,fill=1,stroke=1)
    c.setFillColor(color); c.roundRect(x,y+cardh-6,cardw,6,3,fill=1,stroke=0)
    c.setFillColor(color); c.circle(x+18,y+cardh-22,9,fill=1,stroke=0)
    c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',7); c.drawCentredString(x+18,y+cardh-24.5,num)
    fit_line(c,title,x+33,y+cardh-25,cardw-41,8.5,COL['ink'],True)
    c.setStrokeColor(COL['border']); c.setLineWidth(0.55); c.line(x+12,y+cardh-34,x+cardw-12,y+cardh-34)
    yy=y+cardh-51
    for item in items:
        c.setFillColor(color); c.circle(x+17,yy+2.2,1.7,fill=1,stroke=0)
        fit_line(c,item,x+24,yy,cardw-34,8.1,COL['muted'])
        yy-=17
# Head: the principal effect and direct consequences.
head=c.beginPath(); head.moveTo(733,209); head.lineTo(875,209); head.lineTo(928,278); head.lineTo(875,347); head.lineTo(733,347); head.lineTo(752,278); head.close()
c.setFillColor(COL['navy']); c.drawPath(head,fill=1,stroke=0)
c.setFillColor(COL['cyan']); c.setFont('DejaVu-Bold',7.3); c.drawCentredString(828,326,'EFECTO PRINCIPAL')
c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',12.2); c.drawCentredString(828,305,'DETERIORO')
c.drawCentredString(828,289,'AMBIENTAL')
c.setStrokeColor(HexColor('#6B8496')); c.setLineWidth(0.6); c.line(765,279,895,279)
for j,t in enumerate(['Clima extremo y sequías','Pérdida de biodiversidad','Contaminación y enfermedades','Inseguridad alimentaria']):
    yy=264-j*14
    c.setFillColor(COL['cyan']); c.circle(764,yy+2.2,1.5,fill=1,stroke=0)
    fit_line(c,t,771,yy,135,7.2,COL['white'])
# Footer summary
c.setFillColor(COL['muted']); c.setFont('DejaVu',7.1)
c.drawString(35,72,'La presión ambiental surge de múltiples causas; sus efectos se acumulan y se refuerzan entre sí.')
c.setFont('DejaVu-Bold',6.7); c.setFillColor(COL['blue']); c.drawRightString(925,72,'CAUSAS  →  EFECTO  →  RESPUESTA')
c.showPage()

# Page 2: detailed effects and three action proposals, all as selectable/vector text.
draw_header(c,'EFECTOS Y PROPUESTAS','Acciones preventivas, medibles y adaptables al contexto de cada comunidad.',2)
impacts=[
 ('CLIMA','Olas de calor y sequías','Lluvias extremas, incendios y erosión.'),
 ('BIODIVERSIDAD','Pérdida de especies','Hábitats fragmentados y menor polinización.'),
 ('SALUD','Aire, agua y suelo contaminados','Enfermedades por calor y exposición a tóxicos.'),
 ('BIENESTAR','Menos cosechas y agua','Riesgos para hogares, empleo y economía.'),
]
ix=[32,260,488,716]
for x,(tag,l1,l2) in zip(ix,impacts):
    w=212; y=374; h=72
    c.setFillColor(COL['pale']); c.setStrokeColor(COL['border']); c.setLineWidth(0.8); c.roundRect(x,y,w,h,9,fill=1,stroke=1)
    c.setFillColor(COL['cyan']); c.roundRect(x+8,y+h-25,w-16,18,8,fill=1,stroke=0)
    c.setFillColor(COL['ink']); c.setFont('DejaVu-Bold',7.8); c.drawCentredString(x+w/2,y+h-19,tag)
    fit_line(c,l1,x+12,y+30,w-24,8.1,COL['muted'])
    fit_line(c,l2,x+12,y+15,w-24,7.8,COL['muted'])

# Three generously spaced solution cards.
sols=[
 ('01','ENERGÍA LIMPIA',[
   'Ampliar energía solar y eólica; electrificar servicios locales.',
   'Mejorar eficiencia en viviendas, edificios públicos e industria.',
   'Fortalecer transporte público y movilidad activa segura.',
   'Priorizar escuelas, hospitales y zonas de alta contaminación.'
 ],'INDICADOR: emisiones de CO₂ y consumo de energía fósil ↓',COL['cyan2']),
 ('02','ECONOMÍA CIRCULAR',[
   'Diseñar productos duraderos, reparables y con menos empaque.',
   'Reutilizar, reparar, reciclar y compostar; separar en origen.',
   'Reducir plásticos de un solo uso y desperdicio de alimentos.',
   'Exigir responsabilidad extendida a fabricantes y comercios.'
 ],'INDICADOR: residuos por persona ↓ · recuperación de materiales ↑',COL['cyan2']),
 ('03','RESTAURAR Y GOBERNAR',[
   'Proteger bosques, cuencas, manglares y humedales existentes.',
   'Restaurar suelos degradados con especies nativas y monitoreo.',
   'Vigilar aire y agua; aplicar normas y sanciones ambientales.',
   'Incluir comunidades en educación y vigilancia del territorio.'
 ],'INDICADOR: hábitats restaurados · calidad del agua ↑',COL['green']),
]
cardxs=[32,336,640]; cw=288; cy=126; ch=231
for x,(num,title,items,metric,color) in zip(cardxs,sols):
    draw_card(c,x,cy,cw,ch,title,items,num,color)
    c.setFillColor(COL['pale']); c.roundRect(x+12,cy+12,cw-24,24,6,fill=1,stroke=0)
    fit_line(c,metric,x+20,cy+20,cw-40,7.2,COL['blue'],True)
# Footer
c.setFillColor(COL['muted']); c.setFont('DejaVu',7.2)
c.drawString(35,86,'Para dar seguimiento: fijar línea base, responsables, presupuesto e indicadores; revisar resultados y ajustar acciones cada año.')
c.setFillColor(COL['blue']); c.setFont('DejaVu-Bold',6.7); c.drawRightString(925,86,'PREVENIR  ·  TRANSFORMAR  ·  RESTAURAR')
c.save()
print('Created:',OUT)
