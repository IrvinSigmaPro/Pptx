"""Produce two text-selectable Ishikawa PDFs over the user's supplied blue template."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
ASSET=Path(__file__).resolve().parent/'ishikawa_template_source.png'
OUT=ROOT/'Ishikawa_Deterioro_Ambiental.pdf'
if not ASSET.exists():
    raise FileNotFoundError(f'Missing selected user template crop: {ASSET}')

# This is the blue six-branch design cropped from the user's second reference image.
SRC=Image.open(ASSET).convert('RGB')
SW,SH=SRC.size
UPSCALE=4
CW,CH=SW*UPSCALE,SH*UPSCALE
BG=(252,251,255)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DejaVu',FONT))
pdfmetrics.registerFont(TTFont('DejaVu-Bold',BOLD))

# Clean only the template's printed English labels, leaving its frame, header ribbon,
# cyan category pills, fish tail/head and central spine as the visual base.
def clean_template():
    im=SRC.resize((CW,CH),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    def sc(v): return round(v*UPSCALE)
    # The six original body-text columns are very pale. Replace their old words with
    # the same paper tint; the gold branches are redrawn as vector connectors in the PDF.
    for x1,y1,x2,y2 in [(64,100,339,165),(64,188,340,249)]:
        d.rectangle((sc(x1),sc(y1),sc(x2),sc(y2)),fill=BG)
    # Retint the text-bearing portion of each capsule while preserving the icon badges.
    for x1,y1,x2,y2 in [(91,72,143,91),(171,72,241,91),(267,72,338,91),
                        (90,251,145,272),(171,251,241,272),(267,251,338,272)]:
        d.rounded_rectangle((sc(x1),sc(y1),sc(x2),sc(y2)),radius=sc(7),fill=(137,213,241))
    # Replace the English header on the original blue gradient ribbon.
    left=(49,66,88); right=(57,76,143)
    for xx in range(sc(35),sc(429)):
        t=(xx-sc(35))/max(1,(sc(429)-sc(35)))
        col=tuple(round(left[i]*(1-t)+right[i]*t) for i in range(3))
        d.line((xx,sc(30),xx,sc(53)),fill=col,width=1)
    d.line((sc(191),sc(47),sc(428),sc(47)),fill=(232,174,67),width=max(1,sc(.45)))
    # Cover only the old label inside the dark fish head.
    d.rounded_rectangle((sc(346),sc(166),sc(420),sc(196)),radius=sc(3),fill=(40,56,71))
    return im

TEMPLATE=clean_template()
# PDF uses the exact template aspect ratio plus a lower strip for the three solutions.
PAGE_W=864.0
SCALE=PAGE_W/SW
IMAGE_H=SH*SCALE
SOLUTIONS_H=126.0
PAGE_H=IMAGE_H+SOLUTIONS_H
IMAGE_Y=SOLUTIONS_H
COL={
 'navy':HexColor('#263B4C'),'blue':HexColor('#3D5889'),'cyan':HexColor('#8BD6F0'),
 'cyan2':HexColor('#4AAFD4'),'ink':HexColor('#243B4A'),'muted':HexColor('#506979'),
 'gold':HexColor('#E7AD42'),'green':HexColor('#298D76'),'white':HexColor('#FFFFFF'),
 'pale':HexColor('#F2F8FB'),'border':HexColor('#D4E4EC')}

def px(x): return x*SCALE
def py(y_from_top): return IMAGE_Y+(SH-y_from_top)*SCALE

def fitted(c,text,x,y,maxw,size,color,bold=False,align='left'):
    face='DejaVu-Bold' if bold else 'DejaVu'
    while size>5.4 and stringWidth(text,face,size)>maxw:
        size-=0.2
    c.setFont(face,size); c.setFillColor(color)
    if align=='center': c.drawCentredString(x,y,text)
    elif align=='right': c.drawRightString(x,y,text)
    else: c.drawString(x,y,text)
    return size

def wrap(text,face,size,maxw):
    words=text.split(); lines=[]; cur=''
    for word in words:
        test=(cur+' '+word).strip()
        if cur and stringWidth(test,face,size)>maxw:
            lines.append(cur); cur=word
        else: cur=test
    if cur: lines.append(cur)
    return lines

# Six chip locations in the user's template, ordered left-to-right across the top,
# then left-to-right across the bottom.
CHIPS=[(117,81),(206,81),(302,81),(117,261),(206,261),(302,261)]
BODY=[
 (98,104,145, [0,0]), (193,104,245,[0,0]), (289,104,338,[0,0]),
 (82,191,154,[0,0]), (194,191,247,[0,0]), (289,191,340,[0,0]),
]
# Put all cause/effect labels in vector text over the exact supplied template.
def draw_text_in_template(c,topic):
    # Draw image first; the headings and all body copy below remain selectable PDF text.
    c.drawImage(ImageReader(TEMPLATE),0,IMAGE_Y,width=PAGE_W,height=IMAGE_H,mask='auto')
    # Native title in the original blue banner.
    title=topic['title']
    fitted(c,title,px(52),py(42),px(355),12.0,COL['white'],True)
    # Six category capsules (the original blue template has six branches).
    for ((x,y),label) in zip(CHIPS,topic['chips']):
        fitted(c,label,px(x),py(y),px(63),8.4,COL['ink'],True,'center')
    # Re-draw template-style gold bones, in front of the cleaned body text.
    bones=[((56,98),(96,170)),((151,98),(190,170)),((250,98),(286,170)),
           ((58,258),(80,190)),((151,258),(190,190)),((250,258),(286,190))]
    c.setStrokeColor(COL['gold']); c.setLineWidth(1.8)
    for (x1,y1),(x2,y2) in bones:
        c.line(px(x1),py(y1),px(x2),py(y2))
        c.setFillColor(COL['gold']); c.circle(px(x1),py(y1),2.6,fill=1,stroke=0)
    # Cause and effect text, wrapped to each template branch's safe text column.
    for i,branch in enumerate(topic['branches']):
        x,y,right=BODY[i][0],BODY[i][1],BODY[i][2]
        maxw=px(right-x-2)
        label_size=7.1; body_size=7.0
        # Top slots: 104..164; bottom slots: 191..249. Four compact text rows per branch.
        ys=[y+7,y+17,y+26,y+38,y+47,y+56]
        fitted(c,'CAUSA',px(x),py(ys[0]),maxw,label_size,COL['blue'],True)
        cause_lines=branch['cause']
        for j,line in enumerate(cause_lines[:2]):
            fitted(c,line,px(x),py(ys[1+j]),maxw,body_size,COL['ink'])
        fitted(c,'EFECTO',px(x),py(ys[3]),maxw,label_size,COL['green'],True)
        for j,line in enumerate(branch['effect'][:2]):
            fitted(c,line,px(x),py(ys[4+j]),maxw,body_size,COL['ink'])
    # Restore the template's dark arrow-shaped fish head with a wider text-safe interior.
    headshape=c.beginPath(); headshape.moveTo(px(338),py(126)); headshape.lineTo(px(408),py(126))
    headshape.lineTo(px(428),py(169)); headshape.lineTo(px(408),py(212)); headshape.lineTo(px(338),py(212))
    headshape.lineTo(px(350),py(169)); headshape.close()
    c.setFillColor(COL['navy']); c.drawPath(headshape,fill=1,stroke=0)
    # Head: main problem and its direct consequences, kept inside the arrow silhouette.
    head=topic['head']
    fitted(c,head['label'],px(379),py(135),px(62),5.8,COL['cyan'],True,'center')
    for j,line in enumerate(head['title']):
        fitted(c,line,px(379),py(146+j*10),px(62),7.8,COL['white'],True,'center')
    c.setStrokeColor(HexColor('#6E8797')); c.setLineWidth(.55)
    c.line(px(352),py(166),px(405),py(166))
    for j,line in enumerate(head['effects']):
        yy=175+j*7.2
        c.setFillColor(COL['cyan']); c.circle(px(350),py(yy+1.2),1.05,fill=1,stroke=0)
        fitted(c,line,px(355),py(yy),px(60),5.8,COL['white'])
    # Tiny line explains that the six visible branches expand the four major groups.
    c.setFillColor(COL['muted']); c.setFont('DejaVu',6.2)
    c.drawString(18,IMAGE_Y+5,'Las seis espinas desglosan las causas indicadas para mostrar sus rutas de impacto.')

# Three compact solution cards below the selected template image.
def draw_solutions(c,items):
    margin=18; gap=12; cardw=(PAGE_W-2*margin-2*gap)/3
    y=13; h=101
    colors=[COL['cyan2'],COL['cyan2'],COL['green']]
    for i,(title,desc) in enumerate(items):
        x=margin+i*(cardw+gap); color=colors[i]
        c.setFillColor(COL['white']); c.setStrokeColor(COL['border']); c.setLineWidth(.8)
        c.roundRect(x,y,cardw,h,8,fill=1,stroke=1)
        c.setFillColor(color); c.roundRect(x,y+h-6,cardw,6,3,fill=1,stroke=0)
        c.setFillColor(color); c.circle(x+18,y+h-23,9,fill=1,stroke=0)
        c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',7); c.drawCentredString(x+18,y+h-25.5,str(i+1))
        fitted(c,title,x+34,y+h-27,cardw-46,9.4,COL['ink'],True)
        c.setStrokeColor(COL['border']); c.line(x+12,y+h-37,x+cardw-12,y+h-37)
        lines=wrap(desc,'DejaVu',8.2,cardw-24)
        if len(lines)>4:
            raise ValueError(f'Solution text overflows card {title}: {len(lines)} lines')
        c.setFillColor(COL['muted']); c.setFont('DejaVu',8.2)
        yy=y+h-54
        for line in lines:
            c.drawString(x+12,yy,line); yy-=12

# Topic 1: the environmental deterioration information supplied by the user.
GLOBAL={
 'title':'ISHIKAWA  |  DETERIORO AMBIENTAL',
 'chips':['ENERGÍA E INDUSTRIA','USO DE SUELO','EXPANSIÓN URB./AGRO','AGUAS RESIDUALES','PLÁSTICOS','SOBREEXPLOTACIÓN'],
 'branches':[
  {'cause':['Quema de combustibles','fósiles'],'effect':['Aire contaminado;','gases de efecto invernadero']},
  {'cause':['Deforestación y tala'],'effect':['Hábitats perdidos;','erosión del suelo']},
  {'cause':['Expansión urbana','y agrícola'],'effect':['Fragmentación;','degradación del suelo']},
  {'cause':['Aguas negras sin','tratamiento'],'effect':['Ríos contaminados;','riesgo para la salud']},
  {'cause':['Exceso de plásticos'],'effect':['Agua y fauna','afectadas']},
  {'cause':['Sobreconsumo de agua,','pesca y madera'],'effect':['Agotamiento de','recursos naturales']},
 ],
 'head':{
  'label':'EFECTOS DIRECTOS',
  'title':['DETERIORO','AMBIENTAL'],
  'effects':['Calentamiento y clima extremo','Extinción; erosión del suelo','Agua escasa y contaminada','Enfermedades respiratorias','Pérdidas económicas']},
 'solutions':[
  ('ENERGÍA LIMPIA','Transición a paneles solares y eficiencia energética en hogares, comercios y servicios públicos.'),
  ('AGUA Y BOSQUES','Reforestar con especies nativas y tratar aguas residuales antes de descargarlas.'),
  ('ECONOMÍA CIRCULAR','Separar residuos desde el origen, reciclar materiales y compostar los residuos orgánicos.'),
 ]
}
# Topic 2: contamination and scarcity in local rivers and streams.
WATER={
 'title':'ISHIKAWA  |  CONTAMINACIÓN Y ESCASEZ DE AGUA EN RÍOS Y ARROYOS LOCALES',
 'chips':['DRENAJE','TALLERES','BASURA EN CAUCES','PLÁSTICOS','RIBERAS','AGRO/GANADERÍA'],
 'branches':[
  {'cause':['Descargas domésticas','sin tratamiento'],'effect':['Contaminación','bacteriana del agua']},
  {'cause':['Vertidos de talleres','sin tratamiento'],'effect':['Contaminación química','y bacteriana']},
  {'cause':['Basura en calles,','barrancas y riberas'],'effect':['Cauces tapados;','inundaciones']},
  {'cause':['Desechos plásticos'],'effect':['Microplásticos; daño','a fauna acuática']},
  {'cause':['Tala junto a','los arroyos'],'effect':['Erosión y azolve;','menos infiltración']},
  {'cause':['Fertilizantes, pesticidas','y sobrepastoreo'],'effect':['Escurrimiento tóxico;','menor fertilidad']},
 ],
 'head':{
  'label':'RÍOS Y ARROYOS LOCALES',
  'title':['CONTAMINACIÓN','Y ESCASEZ DE AGUA'],
  'effects':['Falta de agua limpia','Consumo humano y agrícola','Muerte de peces y fauna acuática','Malos olores','Enfermedades digestivas y de piel']},
 'solutions':[
  ('SANEAMIENTO','Instalar filtros domésticos o plantas comunitarias para tratar aguas grises y negras.'),
  ('LIMPIEZA Y RECICLAJE','Poner contenedores en puntos clave, multar tiraderos clandestinos y organizar jornadas de limpieza.'),
  ('REFORESTACIÓN RIBEREÑA','Sembrar árboles nativos en las orillas para proteger el suelo y recargar acuíferos.'),
 ]
}

c=canvas.Canvas(str(OUT),pagesize=(PAGE_W,PAGE_H),pageCompression=1)
c.setTitle('Dos diagramas de Ishikawa — ambiente y agua local')
c.setAuthor('OpenAI')
c.setSubject('Dos problemas; causas, efectos y tres propuestas por diagrama; texto seleccionable')
for topic in (GLOBAL,WATER):
    draw_text_in_template(c,topic)
    draw_solutions(c,topic['solutions'])
    c.showPage()
c.save()
print('Created:',OUT)
