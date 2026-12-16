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
    d=ImageDraw.Draw(src); q=lambda v: round(v*UPSCALE)
    # Empty the full diagram field so no source labels or artwork can show beneath the rewrite.
    d.rectangle((q(38),q(58),q(427),q(286)),fill=BG)
    # Remove the old left fish-tail silhouette as part of the rewrite.
    d.rectangle((q(13),q(121),q(61),q(221)),fill=BG)
    # Keep the template's blue title ribbon, replacing its English label.
    left=(49,66,88); right=(57,76,143)
    for xx in range(q(35),q(429)):
        t=(xx-q(35))/max(1,q(429)-q(35)); col=tuple(round(left[i]*(1-t)+right[i]*t) for i in range(3))
        d.line((xx,q(30),xx,q(53)),fill=col,width=1)
    d.line((q(191),q(47),q(428),q(47)),fill=(232,174,67),width=max(1,q(.45)))
    # Remove the crown watermark and badge entirely.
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
    d=ImageDraw.Draw(src)
    # Clear all old branches, labels, badge circles and the previous black problem head.
    d.rectangle((40*UPSCALE,86*UPSCALE,389*UPSCALE,250*UPSCALE),fill=(255,255,255))
    # Remove the original left tail from the old drawing before rebuilding it.
    d.rectangle((0,135*UPSCALE,70*UPSCALE,205*UPSCALE),fill=(255,255,255))
    # Clear the old heading/subtitle, footer copy and logo without disturbing the frame.
    d.rectangle((44*UPSCALE,25*UPSCALE,364*UPSCALE,78*UPSCALE),fill=(255,255,255))
    d.rectangle((113*UPSCALE,264*UPSCALE,280*UPSCALE,287*UPSCALE),fill=(255,255,255))
    d.rectangle((338*UPSCALE,257*UPSCALE,426*UPSCALE,301*UPSCALE),fill=(255,255,255))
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
    fitted(c,'ISHIKAWA  |  DETERIORO AMBIENTAL',px(52),py(42),SCALE*355,11.7,COL['white'],True)
    # Rebuild the complete blue fishbone on the cleared template field; no old text remains underneath.
    c.setStrokeColor(HexColor('#697FAD')); c.setLineWidth(3.0); c.line(px(67),py(170),px(349),py(170))
    c.setFillColor(HexColor('#566AA2'))
    p=c.beginPath(); p.moveTo(px(40),py(145)); p.lineTo(px(69),py(170)); p.lineTo(px(40),py(195)); p.close(); c.drawPath(p,fill=1,stroke=0)
    # Six clean, gold bones, positioned beside—not through—the copy.
    upper=[(75,101,95),(160,101,180),(245,101,265)]
    lower=[(75,245,95),(160,245,180),(245,245,265)]
    c.setStrokeColor(COL['gold']); c.setLineWidth(1.5)
    for x,y,join in upper: c.line(px(x),py(y),px(join),py(170)); c.setFillColor(COL['gold']); c.circle(px(x),py(y),2.4,fill=1,stroke=0)
    for x,y,join in lower: c.line(px(x),py(y),px(join),py(170)); c.setFillColor(COL['gold']); c.circle(px(x),py(y),2.4,fill=1,stroke=0)
    top=[
      (137,'ENERGÍA E INDUSTRIA',['Quema de carbón, petróleo y gas en transporte e industria'],['Humo y gases de efecto invernadero elevan la temperatura']),
      (222,'USO DE SUELO',['Tala de bosques y expansión de ciudades y cultivos'],['Hábitats fragmentados, erosión y pérdida de especies']),
      (307,'AGUAS Y PLÁSTICOS',['Descargas domésticas sin tratar y desechos plásticos'],['Ríos contaminados; daño a fauna y riesgos para la salud']),
    ]
    bottom=[
      (137,'CONSUMO DE RECURSOS',['Uso excesivo de agua, pesca intensiva y tala maderera'],['Escasez, menor producción y pérdidas económicas']),
      (222,'CLIMA Y SALUD',['Emisiones de transporte, industria y quema de vegetación'],['Calentamiento, olas de calor y enfermedades respiratorias']),
      (307,'BIODIVERSIDAD',['Deforestación y extracción de recursos sin control'],['Extinción de especies y desequilibrio de ecosistemas']),
    ]
    def blue_cell(x,title,causes,effects,top_row=True):
        w=SCALE*72; xpt=px(x)
        if top_row:
            c.setFillColor(HexColor('#8BD6F0')); c.roundRect(xpt-w/2,py(91)-5,w,15,7,fill=1,stroke=0)
            fitted(c,title,xpt,py(88),w-7,6.2,COL['ink'],True,'center')
            y=109
        else:
            c.setFillColor(HexColor('#8BD6F0')); c.roundRect(xpt-w/2,py(252)-5,w,15,7,fill=1,stroke=0)
            fitted(c,title,xpt,py(249),w-7,6.2,COL['ink'],True,'center')
            y=185
        fitted(c,'CAUSA',xpt,py(y),w,6.2,COL['blue'],True,'center')
        cause_lines=[]
        for phrase in causes: cause_lines.extend(wrap(phrase,'DejaVu',5.9,w-8))
        for j,line in enumerate(cause_lines[:3]): fitted(c,line,xpt,py(y+9+j*7),w-8,5.9,COL['ink'],False,'center')
        ey=y+33
        fitted(c,'EFECTO',xpt,py(ey),w,6.2,COL['green'],True,'center')
        effect_lines=[]
        for phrase in effects: effect_lines.extend(wrap(phrase,'DejaVu',5.9,w-8))
        for j,line in enumerate(effect_lines[:2]): fitted(c,line,xpt,py(ey+9+j*7),w-8,5.9,COL['ink'],False,'center')
    for item in top: blue_cell(*item,True)
    for item in bottom: blue_cell(*item,False)
    # Fish head is the problem label, fully redrawn on a blank field.
    p=c.beginPath(); p.moveTo(px(345),py(143)); p.lineTo(px(391),py(143)); p.lineTo(px(417),py(170)); p.lineTo(px(391),py(197)); p.lineTo(px(345),py(197)); p.lineTo(px(357),py(170)); p.close()
    c.setFillColor(COL['navy']); c.drawPath(p,fill=1,stroke=0)
    fitted(c,'PROBLEMA',px(380),py(164),SCALE*49,5.3,COL['cyan'],True,'center')
    fitted(c,'DETERIORO',px(380),py(174),SCALE*49,6.8,COL['white'],True,'center')
    fitted(c,'AMBIENTAL',px(380),py(184),SCALE*49,6.8,COL['white'],True,'center')

def draw_red_diagram(c):
    c.drawImage(ImageReader(RED_BG),IMAGE_X,IMAGE_Y,width=IMAGE_W,height=IMAGE_H,mask='auto')
    fitted(c,'CONTAMINACIÓN Y ESCASEZ DE AGUA',px(214),py(44),SCALE*315,14.0,COL['red'],True,'center')
    fitted(c,'EN RÍOS Y ARROYOS LOCALES',px(214),py(65),SCALE*250,8.5,COL['ink'],True,'center')
    # Rebuild the complete red fishbone from a cleared template field.
    c.setStrokeColor(HexColor('#272727')); c.setLineWidth(3.0); c.line(px(62),py(170),px(346),py(170))
    p=c.beginPath(); p.moveTo(px(42),py(145)); p.lineTo(px(68),py(170)); p.lineTo(px(42),py(195)); p.close()
    c.setFillColor(HexColor('#080808')); c.drawPath(p,fill=1,stroke=0)
    # Six angled branches echo the original red template, with rebuilt copy in separate rows.
    reds=[HexColor('#D74613'),HexColor('#A21510'),HexColor('#68030B')]
    top=[
      (111,'AGUAS RESIDUALES',['Drenajes domésticos y talleres','sin tratar'],['Bacterias y químicos contaminan','el agua']),
      (198,'BASURA EN CAUCES',['Residuos en calles, barrancas','y riberas'],['Taponamientos, inundaciones','y microplásticos']),
      (285,'PLÁSTICOS',['Desechos en ríos y arroyos'],['Daño y muerte de fauna acuática']),
    ]
    bottom=[
      (111,'TALA RIBEREÑA',['Corte de árboles junto','a los cauces'],['Erosión, azolve y menor','infiltración']),
      (198,'AGRICULTURA',['Fertilizantes y pesticidas','en exceso'],['Escurrimiento tóxico y','pérdida de fertilidad']),
      (285,'GANADERÍA',['Sobrepastoreo en las riberas'],['Degradación del suelo y','menor recarga de acuíferos']),
    ]
    # Draw discreet branch strokes outside the text panels.
    c.setStrokeColor(HexColor('#C63D22')); c.setLineWidth(1.4)
    for x in (94,181,268):
        c.line(px(x),py(102),px(x+24),py(167)); c.line(px(x),py(239),px(x+24),py(173))
    def red_cell(item,index,top_row=True):
        x,title,causes,effects=item; center=px(x); width=SCALE*75
        y1,y2=(93,161) if top_row else (180,247)
        # Each solid red area is the replacement for the old label region, not text laid over it.
        color=reds[index%3]
        p=c.beginPath()
        if top_row:
            points=[(x-40,y1),(x+32,y1),(x+40,y2),(x-30,y2)]
        else:
            points=[(x-30,y1),(x+40,y1),(x+30,y2),(x-40,y2)]
        p.moveTo(px(points[0][0]),py(points[0][1]))
        for xx,yy in points[1:]: p.lineTo(px(xx),py(yy))
        p.close(); c.setFillColor(color); c.drawPath(p,fill=1,stroke=0)
        fitted(c,title,center,py(y1+10),width-8,6.4,COL['white'],True,'center')
        fitted(c,'CAUSA',center,py(y1+23),width-8,5.7,COL['white'],True,'center')
        for j,line in enumerate(causes): fitted(c,line,center,py(y1+32+j*8),width-8,5.7,COL['white'],False,'center')
        fitted(c,'EFECTO',center,py(y1+50),width-8,5.7,COL['white'],True,'center')
        for j,line in enumerate(effects): fitted(c,line,center,py(y1+59+j*7),width-8,5.6,COL['white'],False,'center')
    for i,item in enumerate(top): red_cell(item,i,True)
    for i,item in enumerate(bottom): red_cell(item,i,False)
    # The fish head is explicitly rewritten as the local-water problem.
    p=c.beginPath(); p.moveTo(px(339),py(143)); p.lineTo(px(386),py(143)); p.lineTo(px(413),py(170)); p.lineTo(px(386),py(197)); p.lineTo(px(339),py(197)); p.lineTo(px(352),py(170)); p.close()
    c.setFillColor(HexColor('#080808')); c.drawPath(p,fill=1,stroke=0)
    fitted(c,'PROBLEMA',px(379),py(165),SCALE*50,5.3,COL['white'],True,'center')
    fitted(c,'AGUA LOCAL',px(379),py(176),SCALE*50,6.5,COL['white'],True,'center')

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
