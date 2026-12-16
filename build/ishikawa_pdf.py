"""Create two selectable-text Ishikawa diagrams using two different user-supplied templates."""
from pathlib import Path
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
ASSETS=Path(__file__).resolve().parent
BLUE_FILE=ASSETS/'template_blue_source.png'  # blue, six-branch template from reference image 2
RED_FILE=ASSETS/'template_red_source.png'    # red, six-branch template from reference image 2
OUT=ROOT/'Ishikawa_Deterioro_Ambiental.pdf'
if not BLUE_FILE.exists() or not RED_FILE.exists():
    raise FileNotFoundError('Need both cropped user templates in build/template_*_source.png')

W,H=428,302
UPSCALE=4
BG=(252,251,255)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DejaVu',FONT)); pdfmetrics.registerFont(TTFont('DejaVu-Bold',BOLD))

# Clean the original text/branding out of the selected template screenshots before
# placing the user's text. This avoids leaving English labels visible underneath.
def clean_blue():
    src=Image.open(BLUE_FILE).convert('RGB').resize((W*UPSCALE,H*UPSCALE),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(src)
    q=lambda v: round(v*UPSCALE)
    # Fully remove the template's English cause/effect copy, preserving the spine and fish shapes.
    d.rectangle((q(64),q(100),q(339),q(165)),fill=BG)
    d.rectangle((q(64),q(188),q(340),q(249)),fill=BG)
    # Clear English capsule labels without touching their icon badges.
    for x1,y1,x2,y2 in [(91,72,143,91),(171,72,241,91),(267,72,338,91),
                        (90,251,145,272),(171,251,241,272),(267,251,338,272)]:
        d.rounded_rectangle((q(x1),q(y1),q(x2),q(y2)),radius=q(7),fill=(137,213,241))
    # Repaint the original ribbon so its English title is removed, keeping its blue style.
    left=(49,66,88); right=(57,76,143)
    for xx in range(q(35),q(429)):
        t=(xx-q(35))/max(1,q(429)-q(35)); col=tuple(round(left[i]*(1-t)+right[i]*t) for i in range(3))
        d.line((xx,q(30),xx,q(53)),fill=col,width=1)
    d.line((q(191),q(47),q(428),q(47)),fill=(232,174,67),width=max(1,q(.45)))
    # Remove the crown watermark and its gray badge from the source image.
    d.rounded_rectangle((q(383),q(268),q(425),q(296)),radius=q(10),fill=BG)
    return src

RED_PANEL_COLORS=[(211,64,16),(153,15,8),(99,2,10),(211,64,16),(151,12,7),(96,1,9)]
RED_PANEL_POLYS=[
 [(58,96),(130,96),(168,168),(83,168)],
 [(126,96),(214,96),(253,168),(163,168)],
 [(207,96),(299,96),(340,168),(246,168)],
 [(88,171),(167,171),(148,240),(59,240)],
 [(163,171),(253,171),(214,240),(126,240)],
 [(247,171),(340,171),(302,240),(208,240)],
]
def clean_red():
    src=Image.open(RED_FILE).convert('RGB').resize((W*UPSCALE,H*UPSCALE),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(src); q=lambda v: round(v*UPSCALE)
    # Erase the original title and customer-satisfaction subtitle.
    d.rectangle((q(44),q(25),q(364),q(78)),fill=(255,255,255))
    # Replace original People/Process/Technology and Materials/Environment/Management copy
    # inside each red branch with clean, template-colored panels.
    for poly,color in zip(RED_PANEL_POLYS,RED_PANEL_COLORS):
        d.polygon([(q(x),q(y)) for x,y in poly],fill=color)
    # Remove the original consulting footer and bull mark; retain the template frame.
    d.rectangle((q(113),q(264),q(280),q(287)),fill=(255,255,255))
    d.rectangle((q(338),q(257),q(426),q(301)),fill=(255,255,255))
    return src

BLUE_BG=clean_blue(); RED_BG=clean_red()
PAGE_W=864.0; PAGE_H=740.0; IMAGE_W=780.0; SCALE=IMAGE_W/W; IMAGE_H=H*SCALE; IMAGE_X=(PAGE_W-IMAGE_W)/2; IMAGE_Y=PAGE_H-IMAGE_H-8
COL={
 'navy':HexColor('#263B4C'),'blue':HexColor('#3D5889'),'cyan':HexColor('#8BD6F0'),
 'cyan2':HexColor('#4AAFD4'),'ink':HexColor('#243B4A'),'muted':HexColor('#506979'),
 'gold':HexColor('#E7AD42'),'green':HexColor('#298D76'),'white':HexColor('#FFFFFF'),
 'pale':HexColor('#F2F8FB'),'border':HexColor('#D4E4EC'),'red':HexColor('#A21C16'),
 'orange':HexColor('#D74613'),'redpale':HexColor('#FFF5F1')}

def px(x): return IMAGE_X+x*SCALE
def py(y_top): return IMAGE_Y+(H-y_top)*SCALE

def fitted(c,text,x,y,maxw,size,color,bold=False,align='left'):
    face='DejaVu-Bold' if bold else 'DejaVu'
    while size>5.0 and stringWidth(text,face,size)>maxw: size-=0.2
    c.setFont(face,size); c.setFillColor(color)
    if align=='center': c.drawCentredString(x,y,text)
    elif align=='right': c.drawRightString(x,y,text)
    else: c.drawString(x,y,text)
    return size

def wrap(text,face,size,maxw):
    words=text.split(); lines=[]; cur=''
    for word in words:
        test=(cur+' '+word).strip()
        if cur and stringWidth(test,face,size)>maxw: lines.append(cur); cur=word
        else: cur=test
    if cur: lines.append(cur)
    return lines

def draw_impacts(c,items,accent):
    c.setFillColor(COL['ink']); c.setFont('DejaVu-Bold',8.2); c.drawString(18,166,'EFECTOS PRINCIPALES')
    margin=18; gap=10; w=(PAGE_W-2*margin-3*gap)/4; y=119; h=39
    for i,(title,body) in enumerate(items):
        x=margin+i*(w+gap)
        c.setFillColor(COL['pale']); c.setStrokeColor(COL['border']); c.setLineWidth(.7); c.roundRect(x,y,w,h,6,fill=1,stroke=1)
        c.setFillColor(accent); c.setFont('DejaVu-Bold',7.0); c.drawString(x+8,y+25,title)
        lines=wrap(body,'DejaVu',6.9,w-16)
        if len(lines)>2: raise ValueError(f'Impact text too long: {body}')
        c.setFillColor(COL['muted']); c.setFont('DejaVu',6.9)
        for j,line in enumerate(lines): c.drawString(x+8,y+14-j*9,line)

def draw_solutions(c,items,accent):
    margin=18; gap=12; w=(PAGE_W-2*margin-2*gap)/3; y=10; h=101
    for i,(title,body) in enumerate(items):
        x=margin+i*(w+gap)
        c.setFillColor(COL['white']); c.setStrokeColor(COL['border']); c.setLineWidth(.8); c.roundRect(x,y,w,h,8,fill=1,stroke=1)
        c.setFillColor(accent if i<2 else COL['green']); c.roundRect(x,y+h-6,w,6,3,fill=1,stroke=0)
        c.setFillColor(accent if i<2 else COL['green']); c.circle(x+18,y+h-23,9,fill=1,stroke=0)
        c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',7); c.drawCentredString(x+18,y+h-25.5,str(i+1))
        fitted(c,title,x+34,y+h-27,w-46,9.0,COL['ink'],True)
        c.setStrokeColor(COL['border']); c.line(x+12,y+h-38,x+w-12,y+h-38)
        lines=wrap(body,'DejaVu',7.6,w-24)
        if len(lines)>4: raise ValueError(f'Solution text overflows card: {title}')
        c.setFillColor(COL['muted']); c.setFont('DejaVu',7.6)
        for j,line in enumerate(lines): c.drawString(x+12,y+h-54-j*11,line)

def draw_blue_diagram(c):
    c.drawImage(ImageReader(BLUE_BG),IMAGE_X,IMAGE_Y,width=IMAGE_W,height=IMAGE_H,mask='auto')
    fitted(c,'ISHIKAWA  |  DETERIORO AMBIENTAL',px(52),py(42),px(355),11.7,COL['white'],True)
    chip_centers=[(117,81),(206,81),(302,81),(117,261),(206,261),(302,261)]
    labels=['ENERGÍA E INDUSTRIA','USO DE SUELO','EXPANSIÓN URB./AGRO','AGUAS RESIDUALES','PLÁSTICOS','SOBREEXPLOTACIÓN']
    for (x,y),label in zip(chip_centers,labels): fitted(c,label,px(x),py(y),px(63),7.2,COL['ink'],True,'center')
    # Preserve the selected template's gold bones; clean body boxes ensure no English text remains.
    bones=[((56,98),(96,170)),((151,98),(190,170)),((250,98),(286,170)),
           ((58,258),(80,190)),((151,258),(190,190)),((250,258),(286,190))]
    c.setStrokeColor(COL['gold']); c.setLineWidth(1.6)
    for (x1,y1),(x2,y2) in bones:
        c.line(px(x1),py(y1),px(x2),py(y2)); c.setFillColor(COL['gold']); c.circle(px(x1),py(y1),2.3,fill=1,stroke=0)
    # Short, clean Cause -> Effect copy in each of the six original branch spaces.
    branches=[
      (98,104,145,['Quema de combustibles','fósiles'],['Aire contaminado;','gases invernadero']),
      (193,104,245,['Deforestación y tala'],['Hábitats perdidos;','erosión del suelo']),
      (289,104,338,['Expansión urbana','y agrícola'],['Fragmentación;','suelo degradado']),
      (82,191,154,['Aguas negras sin','tratamiento'],['Ríos contaminados;','riesgo a la salud']),
      (194,191,247,['Exceso de plásticos'],['Agua y fauna','afectadas']),
      (289,191,340,['Sobreconsumo de agua,','pesca y madera'],['Recursos','agotados']),
    ]
    for x,y,right,causes,effects in branches:
        maxw=px(right-x)
        fitted(c,'CAUSA',px(x),py(y+7),maxw,6.6,COL['blue'],True)
        for j,line in enumerate(causes): fitted(c,line,px(x),py(y+17+j*8),maxw,6.5,COL['ink'])
        fitted(c,'EFECTO',px(x),py(y+37),maxw,6.6,COL['green'],True)
        for j,line in enumerate(effects): fitted(c,line,px(x),py(y+47+j*8),maxw,6.5,COL['ink'])
    # Template fish head retains the original arrow silhouette and now holds a clear problem label.
    p=c.beginPath(); p.moveTo(px(338),py(126)); p.lineTo(px(408),py(126)); p.lineTo(px(428),py(169)); p.lineTo(px(408),py(212)); p.lineTo(px(338),py(212)); p.lineTo(px(350),py(169)); p.close()
    c.setFillColor(COL['navy']); c.drawPath(p,fill=1,stroke=0)
    fitted(c,'EFECTOS DIRECTOS',px(379),py(135),px(62),5.2,COL['cyan'],True,'center')
    fitted(c,'DETERIORO',px(379),py(147),px(62),7.8,COL['white'],True,'center')
    fitted(c,'AMBIENTAL',px(379),py(157),px(62),7.8,COL['white'],True,'center')

def draw_red_diagram(c):
    c.drawImage(ImageReader(RED_BG),IMAGE_X,IMAGE_Y,width=IMAGE_W,height=IMAGE_H,mask='auto')
    # Restore the numbered badges after clearing the original branch wording.
    badge_xy=[(56,101),(136,101),(220,101),(56,239),(136,239),(220,239)]
    badge_colors=[COL['orange'],COL['red'],COL['red'],COL['orange'],COL['red'],COL['red']]
    for i,((bx,by),color) in enumerate(zip(badge_xy,badge_colors),1):
        c.setFillColor(color); c.circle(px(bx),py(by),SCALE*7.5,fill=1,stroke=0)
        c.setFillColor(COL['white']); c.setFont('DejaVu-Bold',6.2); c.drawCentredString(px(bx),py(by)+2.1,f'{i:02d}')
    # Replace the former black English heading with the local-water problem title.
    fitted(c,'CONTAMINACIÓN Y ESCASEZ DE AGUA',px(214),py(44),px(315),14.0,COL['red'],True,'center')
    fitted(c,'EN RÍOS Y ARROYOS LOCALES',px(214),py(65),px(250),8.5,COL['ink'],True,'center')
    # New text in the six red branch panels; original People/Process/Technology copy was removed.
    branches=[
      (106,108,64,'AGUAS RESIDUALES',['Drenajes domésticos','y talleres sin tratar'],['Químicos y bacterias','contaminan el agua']),
      (190,108,68,'BASURA EN CAUCES',['Residuos en calles,','barrancas y riberas'],['Taponamientos e','inundaciones']),
      (286,108,68,'PLÁSTICOS',['Desechos en ríos','y arroyos'],['Microplásticos; daño','a fauna acuática']),
      (105,178,60,'TALA RIBEREÑA',['Cortar árboles','junto al arroyo'],['Erosión y azolve;','menos infiltración']),
      (190,178,68,'AGRICULTURA',['Fertilizantes y','pesticidas en exceso'],['Escurrimiento tóxico','al agua']),
      (274,178,68,'GANADERÍA',['Sobrepastoreo','en las riberas'],['Pérdida de fertilidad','del suelo']),
    ]
    for i,(cx,title_y,maxw,title,causes,effects) in enumerate(branches):
        width=px(maxw)
        fitted(c,title,px(cx),py(title_y),width,7.6,COL['white'],True,'center')
        base=119 if i<3 else 190
        fitted(c,'CAUSA',px(cx),py(base),width,5.9,COL['white'],True,'center')
        fitted(c,causes[0],px(cx),py(base+8),width,6.0,COL['white'],False,'center')
        fitted(c,causes[1],px(cx),py(base+16),width,6.0,COL['white'],False,'center')
        fitted(c,'EFECTO',px(cx),py(base+28),width,5.9,COL['white'],True,'center')
        fitted(c,effects[0],px(cx),py(base+36),width,6.0,COL['white'],False,'center')
        fitted(c,effects[1],px(cx),py(base+44),width,6.0,COL['white'],False,'center')
    # Clear the white eye and use the black fish head for the central local-water issue.
    p=c.beginPath(); p.moveTo(px(323),py(127)); p.lineTo(px(350),py(127)); p.lineTo(px(379),py(153)); p.lineTo(px(379),py(183)); p.lineTo(px(350),py(211)); p.lineTo(px(323),py(211)); p.close()
    c.setFillColor(HexColor('#050505')); c.drawPath(p,fill=1,stroke=0)
    fitted(c,'PROBLEMA',px(350),py(151),px(35),5.4,COL['white'],True,'center')
    fitted(c,'AGUA LOCAL',px(350),py(163),px(35),6.2,COL['white'],True,'center')

GLOBAL_IMPACTS=[
 ('CLIMA','Calentamiento global y clima extremo.'),
 ('BIODIVERSIDAD','Extinción de especies y erosión del suelo.'),
 ('AGUA','Escasez y contaminación del agua.'),
 ('SALUD / ECONOMÍA','Enfermedades respiratorias y pérdidas económicas.'),
]
WATER_IMPACTS=[
 ('AGUA LIMPIA','Falta para consumo humano y agrícola.'),
 ('FAUNA','Muerte de peces y fauna acuática.'),
 ('ENTORNO','Malos olores y deterioro de los cauces.'),
 ('SALUD','Enfermedades gastrointestinales y de la piel.'),
]
GLOBAL_SOLUTIONS=[
 ('ENERGÍA LIMPIA','Transición a paneles solares y eficiencia energética en hogares, comercios y servicios públicos.'),
 ('AGUA Y BOSQUES','Reforestar con especies nativas y tratar las aguas residuales antes de descargarlas.'),
 ('ECONOMÍA CIRCULAR','Separar residuos, reciclar materiales y compostar los residuos orgánicos.'),
]
WATER_SOLUTIONS=[
 ('SANEAMIENTO','Instalar filtros domésticos o plantas comunitarias para tratar aguas grises y negras.'),
 ('LIMPIEZA Y RECICLAJE','Poner contenedores en puntos clave, multar tiraderos clandestinos y hacer jornadas de limpieza.'),
 ('REFORESTACIÓN RIBEREÑA','Sembrar árboles nativos en las orillas para proteger el suelo y recargar acuíferos.'),
]

c=canvas.Canvas(str(OUT),pagesize=(PAGE_W,PAGE_H),pageCompression=1)
c.setTitle('Dos diagramas Ishikawa en plantillas distintas')
c.setAuthor('OpenAI'); c.setSubject('Plantillas del usuario, texto seleccionable, causas, efectos y propuestas')
# Page 1: blue template for environmental deterioration; crown watermark removed from source.
draw_blue_diagram(c)
draw_impacts(c,GLOBAL_IMPACTS,COL['cyan2']); draw_solutions(c,GLOBAL_SOLUTIONS,COL['cyan2'])
c.showPage()
# Page 2: distinct red template for local river/stream pollution; footer logo removed.
draw_red_diagram(c)
draw_impacts(c,WATER_IMPACTS,COL['orange']); draw_solutions(c,WATER_SOLUTIONS,COL['orange'])
c.showPage(); c.save()
print('Created:',OUT)
