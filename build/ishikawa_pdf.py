"""Create two selectable-text Ishikawa diagrams using two different user-supplied templates."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageChops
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
WATER_FILE=ASSETS/'water_background.png'    # pale local-stream artwork used only on page 2
OUT=ROOT/'Ishikawa_Deterioro_Ambiental.pdf'
if not BLUE_FILE.exists() or not RED_FILE.exists() or not WATER_FILE.exists():
    raise FileNotFoundError('Need both source templates and build/water_background.png')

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
    # Add a pale stream-and-riverbank illustration behind page 2's rebuilt fishbone.
    x0,y0,x1,y1=12*UPSCALE,78*UPSCALE,416*UPSCALE,291*UPSCALE
    size=(x1-x0,y1-y0); sw,sh=size
    art=ImageOps.fit(Image.open(WATER_FILE).convert('RGB'),size,method=Image.Resampling.LANCZOS,centering=(0.5,0.58))
    pale=Image.blend(art,Image.new('RGB',size,(255,255,255)),0.20)
    fade=18*UPSCALE; max_alpha=118
    xm=Image.new('L',(sw,1)); xm.putdata([int(max_alpha*min(1,x/fade,(sw-1-x)/fade)) for x in range(sw)])
    ym=Image.new('L',(1,sh)); ym.putdata([int(max_alpha*min(1,y/fade,(sh-1-y)/fade)) for y in range(sh)])
    mask=ImageChops.darker(xm.resize(size),ym.resize(size))
    src.paste(pale,(x0,y0),mask)
    return src

BLUE_BG=clean_blue(); RED_BG=clean_red()
PAGE_W=864.0; PAGE_H=560.0; IMAGE_W=780.0; SCALE=IMAGE_W/W; IMAGE_H=H*SCALE; IMAGE_X=(PAGE_W-IMAGE_W)/2; IMAGE_Y=PAGE_H-IMAGE_H-8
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

def draw_blue_diagram(c):
    c.drawImage(ImageReader(BLUE_BG),IMAGE_X,IMAGE_Y,width=IMAGE_W,height=IMAGE_H,mask='auto')
    fitted(c,'ISHIKAWA  |  DETERIORO AMBIENTAL',px(52),py(42),SCALE*355,11.7,COL['white'],True)
    c.setStrokeColor(HexColor('#697FAD')); c.setLineWidth(3.0); c.line(px(67),py(170),px(349),py(170))
    c.setFillColor(HexColor('#566AA2'))
    p=c.beginPath(); p.moveTo(px(40),py(145)); p.lineTo(px(69),py(170)); p.lineTo(px(40),py(195)); p.close(); c.drawPath(p,fill=1,stroke=0)
    upper=[(80,88,101),(170,88,186),(255,88,271)]
    lower=[(80,278,101),(170,278,186),(255,278,271)]
    c.setStrokeColor(COL['gold']); c.setLineWidth(1.5)
    for x,y,join in upper: c.line(px(x),py(y),px(join),py(170)); c.setFillColor(COL['gold']); c.circle(px(x),py(y),2.4,fill=1,stroke=0)
    for x,y,join in lower: c.line(px(x),py(y),px(join),py(170)); c.setFillColor(COL['gold']); c.circle(px(x),py(y),2.4,fill=1,stroke=0)
    top=[
      (137,'ENERGÍA E INDUSTRIA',['Quema de carbón, petróleo y gas para electricidad, transporte, fábricas y hogares'],['Gases de efecto invernadero: calentamiento global, clima extremo, sequías y enfermedades respiratorias']),
      (222,'USO DE SUELO',['Deforestación, tala e incendios forestales; expansión de ciudades, caminos y agricultura'],['Destruye hábitats, extingue especies, erosiona suelos y reduce fertilidad y captura de carbono']),
      (307,'AGUA Y RECURSOS',['Aguas negras sin tratar y plásticos; sobreconsumo de agua, pesca intensiva y extracción de madera'],['Agota y contamina agua dulce, daña fauna y ecosistemas, provoca enfermedades y pérdidas económicas']),
    ]
    solutions=[
      (137,'ENERGÍA LIMPIA','Instalar paneles solares y almacenamiento; cambiar a iluminación LED y mejorar eficiencia en hogares, comercios y servicios públicos.'),
      (222,'AGUA Y BOSQUES','Reforestar con especies nativas, cuidar zonas ribereñas, restaurar suelos y tratar aguas residuales antes de descargarlas.'),
      (307,'ECONOMÍA CIRCULAR','Separar residuos desde casa, reutilizar, reciclar papel, vidrio y plásticos, compostar orgánicos y evitar desechables.'),
    ]
    def centered_lines(lines,x,y,width,size,max_lines,line_gap=7):
        rows=[]
        for phrase in lines: rows.extend(wrap(phrase,'DejaVu',size,width))
        if len(rows)>max_lines: raise ValueError(f'Text does not fit fish branch: {rows}')
        for j,line in enumerate(rows): fitted(c,line,x,py(y+j*line_gap),width,size,COL['ink'],False,'center')
    panel_fill=HexColor('#EAF8FC'); panel_edge=HexColor('#77C8E5')
    boxw=SCALE*70; textw=SCALE*58
    # Blue cards are the branch fields: copy is centered inside them and bones stay in the gutters.
    for x,title,causes,effects in top:
        center=px(x); left=center-boxw/2; bottom=py(168); height=SCALE*85
        c.setFillColor(panel_fill); c.setStrokeColor(panel_edge); c.setLineWidth(.8)
        c.roundRect(left,bottom,boxw,height,6,fill=1,stroke=1)
        fitted(c,title,center,py(94),textw,6.5,COL['ink'],True,'center')
        fitted(c,'CAUSA',center,py(105),textw,6.1,COL['blue'],True,'center')
        centered_lines(causes,center,113,textw,5.8,4,6)
        fitted(c,'EFECTO',center,py(137),textw,6.1,COL['green'],True,'center')
        centered_lines(effects,center,145,textw,5.8,4,6)
    for i,(x,title,body) in enumerate(solutions,1):
        center=px(x); left=center-boxw/2; bottom=py(274); height=SCALE*97
        c.setFillColor(panel_fill); c.setStrokeColor(panel_edge); c.setLineWidth(.8)
        c.roundRect(left,bottom,boxw,height,6,fill=1,stroke=1)
        fitted(c,f'SOLUCIÓN {i}',center,py(190),textw,6.4,COL['green'],True,'center')
        fitted(c,title,center,py(202),textw,6.2,COL['ink'],True,'center')
        centered_lines([body],center,213,textw,5.8,7,7)
    p=c.beginPath(); p.moveTo(px(345),py(143)); p.lineTo(px(391),py(143)); p.lineTo(px(417),py(170)); p.lineTo(px(391),py(197)); p.lineTo(px(345),py(197)); p.lineTo(px(357),py(170)); p.close()
    c.setFillColor(COL['navy']); c.drawPath(p,fill=1,stroke=0)
    fitted(c,'PROBLEMA',px(380),py(164),SCALE*49,5.3,COL['cyan'],True,'center')
    fitted(c,'DETERIORO',px(380),py(174),SCALE*49,6.8,COL['white'],True,'center')
    fitted(c,'AMBIENTAL',px(380),py(184),SCALE*49,6.8,COL['white'],True,'center')

def draw_red_diagram(c):
    c.drawImage(ImageReader(RED_BG),IMAGE_X,IMAGE_Y,width=IMAGE_W,height=IMAGE_H,mask='auto')
    fitted(c,'CONTAMINACIÓN Y ESCASEZ DE AGUA',px(214),py(44),SCALE*315,14.0,COL['red'],True,'center')
    fitted(c,'EN RÍOS Y ARROYOS LOCALES',px(214),py(65),SCALE*250,8.5,COL['ink'],True,'center')
    c.setStrokeColor(HexColor('#272727')); c.setLineWidth(3.0); c.line(px(62),py(170),px(346),py(170))
    p=c.beginPath(); p.moveTo(px(42),py(145)); p.lineTo(px(68),py(170)); p.lineTo(px(42),py(195)); p.close()
    c.setFillColor(HexColor('#080808')); c.drawPath(p,fill=1,stroke=0)
    reds=[HexColor('#D74613'),HexColor('#A21510'),HexColor('#68030B')]
    top=[
      (111,'AGUAS RESIDUALES',['Drenajes domésticos y talleres descargan sin tratamiento'],['Escasez de agua limpia para consumo y agricultura; malos olores y enfermedades gastrointestinales o de piel']),
      (198,'BASURA Y PLÁSTICOS',['Residuos en calles, barrancas y riberas; plásticos en los cauces'],['Taponamientos, inundaciones, microplásticos y muerte de fauna acuática']),
      (285,'TALA Y ACTIVIDAD RURAL',['Tala ribereña, fertilizantes, pesticidas y sobrepastoreo'],['Escurrimiento tóxico, erosión, azolve, menor infiltración y pérdida de fertilidad']),
    ]
    solutions=[
      (111,'SANEAMIENTO','Instalar filtros domésticos y plantas comunitarias para tratar aguas grises y negras antes de descargar.'),
      (198,'CONTENEDORES Y LIMPIEZA','Colocar contenedores en sitios críticos, sancionar tiraderos clandestinos y organizar jornadas periódicas.'),
      (285,'REFORESTACIÓN RIBEREÑA','Sembrar árboles nativos en las riberas para estabilizar el suelo, reducir azolve y recargar acuíferos.'),
    ]
    c.setStrokeColor(HexColor('#C63D22')); c.setLineWidth(1.4)
    for x in (94,181,268):
        c.line(px(x),py(95),px(x+24),py(167)); c.line(px(x),py(278),px(x+24),py(173))
    def draw_panel(x,y1,y2,color):
        p=c.beginPath(); points=[(x-40,y1),(x+32,y1),(x+40,y2),(x-30,y2)]
        p.moveTo(px(points[0][0]),py(points[0][1]))
        for xx,yy in points[1:]: p.lineTo(px(xx),py(yy))
        p.close(); c.setFillColor(color); c.drawPath(p,fill=1,stroke=0)
    for i,(x,title,causes,effects) in enumerate(top):
        center=px(x); width=SCALE*75; color=reds[i]
        draw_panel(x,91,168,color)
        fitted(c,title,center,py(101),width-8,6.2,COL['white'],True,'center')
        fitted(c,'CAUSA',center,py(113),width-8,5.6,COL['white'],True,'center')
        cause_rows=[]
        for phrase in causes: cause_rows.extend(wrap(phrase,'DejaVu',5.4,width-12))
        if len(cause_rows)>2: raise ValueError(f'Red cause text does not fit: {title}: {cause_rows}')
        for j,line in enumerate(cause_rows): fitted(c,line,center,py(122+j*8),width-12,5.4,COL['white'],False,'center')
        fitted(c,'EFECTO',center,py(141),width-8,5.6,COL['white'],True,'center')
        effect_rows=[]
        for phrase in effects: effect_rows.extend(wrap(phrase,'DejaVu',5.3,width-12))
        if len(effect_rows)>3: raise ValueError(f'Red effect text does not fit: {title}: {effect_rows}')
        for j,line in enumerate(effect_rows): fitted(c,line,center,py(150+j*7),width-12,5.3,COL['white'],False,'center')
    for i,(x,title,body) in enumerate(solutions,1):
        center=px(x); width=SCALE*75; color=reds[i-1]
        draw_panel(x,176,278,color)
        fitted(c,f'SOLUCIÓN {i}',center,py(188),width-8,5.9,COL['white'],True,'center')
        fitted(c,title,center,py(199),width-8,6.0,COL['white'],True,'center')
        rows=wrap(body,'DejaVu',5.7,width-12)
        if len(rows)>5: raise ValueError(f'Red solution text does not fit: {title}: {rows}')
        for j,line in enumerate(rows): fitted(c,line,center,py(216+j*10),width-12,5.7,COL['white'],False,'center')
    p=c.beginPath(); p.moveTo(px(339),py(143)); p.lineTo(px(386),py(143)); p.lineTo(px(413),py(170)); p.lineTo(px(386),py(197)); p.lineTo(px(339),py(197)); p.lineTo(px(352),py(170)); p.close()
    c.setFillColor(HexColor('#080808')); c.drawPath(p,fill=1,stroke=0)
    fitted(c,'PROBLEMA',px(379),py(162),SCALE*50,5.3,COL['white'],True,'center')
    fitted(c,'CONTAMINACIÓN',px(379),py(172),SCALE*50,5.5,COL['white'],True,'center')
    fitted(c,'Y ESCASEZ DE AGUA',px(379),py(182),SCALE*50,5.1,COL['white'],True,'center')

c=canvas.Canvas(str(OUT),pagesize=(PAGE_W,PAGE_H),pageCompression=1)
c.setTitle('Dos diagramas Ishikawa en plantillas distintas')
c.setAuthor('OpenAI'); c.setSubject('Plantillas del usuario, texto seleccionable, causas, efectos y propuestas')
# Page 1: blue template for environmental deterioration; crown watermark removed from source.
draw_blue_diagram(c)
c.showPage()
# Page 2: distinct red template for local river/stream pollution; footer logo removed.
draw_red_diagram(c)
c.showPage(); c.save()
print('Created:',OUT)
