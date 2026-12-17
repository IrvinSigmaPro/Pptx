"""Use the user's supplied green sustainable-development infographic as the actual template."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
ASSETS=Path(__file__).resolve().parent
TEMPLATE=ASSETS/'user_green_template.png'
# Downloaded image credits: Lisa Fotios/Pexels (photo 3264779) and Katie Kain/USFWS (public domain).
POLLUTION=ASSETS/'river_pollution_banner.jpg'
RESTORATION=ASSETS/'river_restoration_insert.jpg'
OUT=ROOT/'Infografia_Tecnologia_Restauracion_Rios.pdf'
for asset in (TEMPLATE,POLLUTION,RESTORATION):
    if not asset.exists():
        raise FileNotFoundError(f'Falta un recurso de la plantilla o foto: {asset}')
# The original template crop is 150 x 315 pixels. Keep its exact tall proportions.
S=3.2; W=150*S; H=315*S
PAPER=HexColor('#F6F8EA'); DEEP=HexColor('#315E36'); GREEN=HexColor('#557F50')
MID=HexColor('#7E9B72'); BORDER=HexColor('#C9DCCB'); TEXT=HexColor('#303D31'); MUTED=HexColor('#71836B')
PALE=HexColor('#F7F7EB'); SAGE=HexColor('#CBDDD0'); TEAL=HexColor('#4E9080'); BLUE=HexColor('#5C8290'); GOLD=HexColor('#D6A949')

c=canvas.Canvas(str(OUT),pagesize=(W,H))
c.setTitle('Restaurar ríos y arroyos locales: tecnología, normas y soluciones')
c.setAuthor('Infografía escolar basada en la plantilla de desarrollo sostenible proporcionada')
c.drawImage(ImageReader(str(TEMPLATE)),0,0,width=W,height=H,mask='auto')
# Clear the source wording inside the template's content grid, preserving its frame and palette.
c.setFillColor(SAGE); c.rect(24*S,(315-221)*S,123*S,169*S,fill=1,stroke=0)
# Add a downloaded riparian-restoration photo in the template's original lower-right illustration slot.
c.drawImage(ImageReader(str(RESTORATION)),85*S,(315-222)*S,width=62*S,height=44*S,mask='auto')

def box_top(x,y,w,h,fill=PALE,stroke=BORDER,r=2.3):
    c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(.85)
    c.roundRect(x*S,(315-y-h)*S,w*S,h*S,r*S,fill=1,stroke=1)

def line_text(x,baseline_top,text,size=7,color=TEXT,bold=False,align='left'):
    face='Helvetica-Bold' if bold else 'Helvetica'
    c.setFont(face,size); c.setFillColor(color)
    yy=H-baseline_top*S
    if align=='center': c.drawCentredString(x*S,yy,text)
    elif align=='right': c.drawRightString(x*S,yy,text)
    else: c.drawString(x*S,yy,text)

def para_top(text,x,top_y,w,size=7.4,leading=9.0,color=TEXT,align='left'):
    st=ParagraphStyle('p',fontName='Helvetica',fontSize=size,leading=leading,textColor=color,alignment=TA_CENTER if align=='center' else TA_LEFT)
    p=Paragraph(text,st); ww,hh=p.wrap(w*S,1000)
    p.drawOn(c,x*S,H-top_y*S-hh)
    return hh/S

def card(x,y,w,h,title,body,head_size=8.1,body_size=7.4,leading=9.0):
    box_top(x,y,w,h,PALE,BORDER,2.0)
    line_text(x+3,y+8.2,title,head_size,DEEP,True)
    height=para_top(body,x+3,y+11.3,w-6,body_size,leading)
    if height > (h-13.2):
        raise ValueError(f'Contenido excede tarjeta {title}: {height:.1f} > {h-13.2:.1f} unidades')

# Keep the supplied headline position and capsule, adding the downloaded pollution photo as a soft header background.
c.drawImage(ImageReader(str(POLLUTION)),39*S,H-42*S,width=104*S,height=35*S,mask='auto')
line_text(91,15.0,'RÍOS Y ARROYOS LOCALES',6.6,GREEN,True,'center')
line_text(91,24.0,'TECNOLOGÍA PARA',13.2,DEEP,True,'center')
line_text(91,36.8,'RESTAURAR LOS RÍOS',13.2,DEEP,True,'center')
c.setFillColor(GREEN); c.roundRect(40*S,(315-52)*S,100*S,7*S,3*S,fill=1,stroke=0)
line_text(90,49.0,'AGUA LIMPIA · PROTECCIÓN AMBIENTAL',6.1,white,True,'center')

# Keep the actual template's six-card, two-column arrangement and replace its wording.
card(27,53,57,61,'PROBLEMA LOCAL',
     'Las descargas domésticas y de talleres sin tratamiento, la basura y la pérdida de vegetación ribereña deterioran el agua. Puede haber menos agua segura, daño a fauna y flora, erosión y riesgos sanitarios. Para conocer el estado real se necesitan observaciones y muestreos: el olor o color no identifican todos los contaminantes.',8.1,7.25,8.7)
card(87,53,57,37,'CAUSAS',
     '<b>Aguas residuales</b> domésticas y de talleres; <b>plásticos y basura</b> arrastrados desde calles y barrancas; <b>tala, agroquímicos y sobrepastoreo</b> ligados a expansión rural que degradan las riberas.',8.1,7.2,8.4)
card(87,93,57,37,'EFECTOS',
     'Agua de menor calidad; malos olores y riesgos sanitarios; obstrucciones e inundaciones; microplásticos; erosión, pérdida de hábitat y menor infiltración.',8.1,7.2,8.4)
card(27,116,57,54,'TECNOLOGÍA ÚTIL',
     '<b>1. Detectar:</b> mapear descargas y registrar fecha/lluvia; sensores calibrados observan pH, temperatura, turbidez y oxígeno disuelto.<br/><b>2. Prevenir y tratar:</b> reparar fugas, retirar residuos; usar rejillas, sedimentación y procesos biológicos adecuados. Humedales construidos son opción si el sitio y mantenimiento lo permiten.<br/><b>3. Verificar:</b> comparar muestras antes y después; laboratorio analiza DQO/COT, color o toxicidad según el caso. Sensores orientan, no certifican cumplimiento.',8.0,7.15,8.5)
card(87,133,57,47,'NORMATIVA VIGENTE',
     '<b>Ley General de Aguas (2025):</b> derecho al agua y saneamiento; uso equitativo y sustentable.<br/><b>Ley de Aguas Nacionales:</b> reformada por el decreto de 2025; consulta el texto vigente.<br/><b>NOM-001-SEMARNAT-2021:</b> límites permisibles para descargas a cuerpos receptores propiedad de la nación.',8.0,7.0,8.2)
card(27,173,57,46,'TRES SOLUCIONES',
     '<b>1. Saneamiento:</b> tratar aguas residuales y mantener drenajes.<br/><b>2. Limpieza:</b> contenedores, separación y jornadas seguras; reportar tiraderos.<br/><b>3. Reforestación:</b> especies nativas, control de erosión y protección de riberas.',8.0,7.0,8.3)

# Preserve the original template's data/metrics band and three circular visual indicators.
box_top(27,221,118,58,PALE,BORDER,2.0)
line_text(86,228.2,'INDICADORES PARA MEDIR LA RECUPERACIÓN',7.6,DEEP,True,'center')
items=[(49,'pH','Acidez y\ntemperatura'),(86,'OD','Turbidez y\noxígeno disuelto'),(123,'DQO','Carga orgánica\n(DQO / COT)')]
for idx,(cx,label,desc) in enumerate(items):
    cy=(315-247)*S
    radius=12.5*S
    color=[GREEN,TEAL,BLUE][idx]
    c.setStrokeColor(HexColor('#D5E4D6')); c.setLineWidth(5.0); c.circle(cx*S,cy,radius,fill=0,stroke=1)
    c.setStrokeColor(color); c.arc((cx-12.5)*S,cy-radius,(cx+12.5)*S,cy+radius,30,290)
    c.setFillColor(DEEP); c.setFont('Helvetica-Bold',8.2); c.drawCentredString(cx*S,cy-2.8,label)
    para_top(desc,cx-17,262,34,5.7,6.3,TEXT,'center')
line_text(86,277.3,'Sensores orientan; el laboratorio verifica los parámetros.',5.5,MID,True,'center')

# The supplied template's planting illustration is retained as the visual anchor.
# Replace its source/brand footer with the assignment references.
box_top(27,286,118,24,PALE,PALE,1.5)
line_text(86,291.5,'FUENTES CONSULTADAS',6.4,DEEP,True,'center')
para_top('SEMARNAT (2022), <link href="https://www.gob.mx/semarnat/prensa/se-publica-nom-001-semarnat-2021-que-establece-limites-de-contaminantes-en-descargas-de-aguas-residuales" color="#557F50">divulgación NOM-001</link>; Colegio de Ingenieros Civiles de México (2022), <link href="https://www.eluniversal.com.mx/opinion/colegio-de-ingenieros-civiles-de-mexico/la-calidad-de-las-aguas-tratadas-en-mexico/" color="#557F50">análisis de aguas tratadas</link>.<br/>DOF (2025), <link href="https://dof.gob.mx/nota_detalle.php?codigo=5775799&amp;fecha=11%2F12%2F2025" color="#557F50">Ley General de Aguas</link>; SEMARNAT, <link href="https://dof.gob.mx/normasOficiales/9041/semarnat/semarnat.html" color="#557F50">NOM-001</link>.<br/>Fotos: Lisa Fotios / <link href="https://pexels.com/photo/trash-on-body-of-water-3264779" color="#557F50">Pexels</link>; Katie Kain / <link href="https://fws.gov/media/newly-planted-riparian-restoration-project" color="#557F50">USFWS (dominio público)</link>.',
        30,294,112,5.0,6.0,MUTED,'center')

c.save()
print(OUT)
