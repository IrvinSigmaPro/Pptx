"""Use the user's supplied sustainable-development infographic template with a water-blue background."""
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
TEMPLATE=ASSETS/'user_water_template.png'
# Downloaded photo credits: Collab Media/Pexels (polluted river) and Washington State Ecology / Port of Tacoma (restored stream).
RIVER_BACKGROUND=ASSETS/'river_restoration_banner.jpg'
POLLUTED_RIVER=ASSETS/'river_pollution_insert.jpg'
OUT=ROOT/'Infografia_Tecnologia_Restauracion_Rios.pdf'
for asset in (TEMPLATE,RIVER_BACKGROUND,POLLUTED_RIVER):
    if not asset.exists():
        raise FileNotFoundError(f'Falta un recurso de la plantilla o foto: {asset}')
# The original template crop is 150 x 315 pixels. Keep its exact tall proportions.
S=3.2; W=150*S; H=315*S
PAPER=HexColor('#F6F8EA'); DEEP=HexColor('#315E36'); GREEN=HexColor('#557F50')
MID=HexColor('#7E9B72'); BORDER=HexColor('#C9DCCB'); TEXT=HexColor('#303D31'); MUTED=HexColor('#71836B')
PALE=HexColor('#F7F7EB'); SAGE=HexColor('#BEDDE2'); TEAL=HexColor('#4E9080'); BLUE=HexColor('#5C8290'); GOLD=HexColor('#D6A949')

c=canvas.Canvas(str(OUT),pagesize=(W,H))
c.setTitle('Restaurar ríos y arroyos locales: tecnología, normas y soluciones')
c.setAuthor('Infografía escolar basada en la plantilla de desarrollo sostenible proporcionada')
c.drawImage(ImageReader(str(TEMPLATE)),0,0,width=W,height=H,mask='auto')
# Clear the source wording inside the template's content grid, preserving its frame and palette.
c.setFillColor(SAGE); c.rect(24*S,(315-221)*S,123*S,169*S,fill=1,stroke=0)
# Add a downloaded polluted-river photo in the template's original lower-right illustration slot.
c.drawImage(ImageReader(str(POLLUTED_RIVER)),84*S,(315-222)*S,width=63*S,height=46*S,mask='auto')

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

# Keep the supplied headline position and capsule, adding a downloaded restored-river photo as the header background.
c.drawImage(ImageReader(str(RIVER_BACKGROUND)),27*S,H-45*S,width=120*S,height=40*S,mask='auto')
line_text(91,15.0,'RÍOS Y ARROYOS LOCALES',6.6,GREEN,True,'center')
line_text(91,24.0,'TECNOLOGÍA PARA',13.2,DEEP,True,'center')
line_text(91,36.8,'RESTAURAR LOS RÍOS',13.2,DEEP,True,'center')
c.setFillColor(GREEN); c.roundRect(40*S,(315-52)*S,100*S,7*S,3*S,fill=1,stroke=0)
line_text(90,49.0,'AGUA LIMPIA · PROTECCIÓN AMBIENTAL',6.1,white,True,'center')

# Keep the actual template's six-card, two-column arrangement and replace its wording.
card(27,53,57,61,'PROBLEMA LOCAL',
     'Las descargas domésticas y de talleres sin tratamiento, la basura y la pérdida de vegetación ribereña deterioran el agua. La lluvia arrastra residuos desde calles y barrancas. Puede haber menos agua segura, daños a fauna y flora, erosión, cambios en el cauce y riesgos sanitarios. La cuenca conecta zonas altas con el arroyo: lo que se tira lejos puede llegar al agua. También influyen conexiones de drenaje equivocadas y extracción excesiva de agua. Olor y color no identifican todos los contaminantes: se requieren muestreos en varios puntos y fechas; la cuenca se recupera controlando fuentes, no solo limpiando la superficie.',8.1,7.25,8.7)
card(87,53,57,37,'CAUSAS',
     '<b>Descargas domésticas y de talleres</b>, más escorrentía urbana; <b>bolsas y botellas</b> tiradas en calles o barrancas; <b>tala, cambio de uso de suelo, agroquímicos y sobrepastoreo</b>, que reducen vegetación y aumentan sedimentos. La lluvia también arrastra aceites y fertilizantes desde superficies pavimentadas y altera la calidad del agua.',8.1,7.2,8.4)
card(87,93,57,37,'EFECTOS',
     'Menos agua apta y exposición a microorganismos; olores y basura que obstruyen cauces e incrementan inundaciones; sedimentos y plásticos dañan fauna y hábitat. Menos sombra y raíces elevan la temperatura del agua, favorecen erosión y reducen infiltración y recarga. La escasez perjudica actividades comunitarias y la vida acuática.',8.1,7.2,8.4)
card(27,116,57,54,'TECNOLOGÍA ÚTIL',
     '<b>1. Detectar:</b> mapear puntos aguas arriba/abajo y registrar fecha y lluvia; sensores calibrados miden pH, temperatura, turbidez y oxígeno disuelto.<br/><b>2. Prevenir y tratar:</b> reparar fugas, retirar basura y separar drenajes donde corresponda; usar rejillas y sedimentación para sólidos, y tratamiento biológico según caudal. Humedales construidos pueden complementar si hay diseño y mantenimiento; desinfectar/reutilizar solo bajo reglas aplicables.<br/><b>3. Verificar:</b> comparar muestras antes/después; laboratorio analiza DQO/COT, color o toxicidad cuando aplique. Los sensores orientan, pero no certifican cumplimiento.',8.0,7.15,8.5)
card(87,133,57,47,'NORMATIVA VIGENTE',
     '<b>Ley General de Aguas (2025):</b> derecho al agua y saneamiento; uso equitativo y sustentable con coordinación entre gobiernos.<br/><b>Ley de Aguas Nacionales:</b> reformada en 2025; revisar texto vigente, permisos y obligaciones de descarga.<br/><b>LGEEPA:</b> prevención/control de contaminación y tratamiento previo. <b>NOM-001-SEMARNAT-2021:</b> límites para descargas a cuerpos receptores de la nación; el alcantarillado municipal tiene reglas específicas. La autoridad y el muestreo verifican el cumplimiento.',8.0,7.0,8.2)
card(27,173,57,46,'TRES SOLUCIONES',
     '<b>1. Saneamiento:</b> tratar aguas residuales, reparar fugas y dar mantenimiento al sistema según el caudal.<br/><b>2. Limpieza:</b> poner contenedores, separar residuos, organizar jornadas seguras y reportar puntos de basura.<br/><b>3. Reforestación:</b> plantar nativas y proteger la franja ribereña. Raíces estabilizan suelo y dan sombra; controlar erosión/pastoreo y revisar supervivencia durante varios años. Coordinar vecinos y autoridades ayuda a mantener las acciones.',8.0,7.0,8.3)

# Preserve the original template's data/metrics band and three circular visual indicators.
box_top(27,221,118,58,PALE,BORDER,2.0)
line_text(86,228.2,'INDICADORES PARA MEDIR LA RECUPERACIÓN',7.6,DEEP,True,'center')
items=[(49,'pH / T','Sonda: acidez y temperatura; cambios bruscos alteran el hábitat.'),(86,'OD / TURB.','Sonda: oxígeno disuelto y partículas en suspensión.'),(123,'DQO / COT','Laboratorio estima la materia orgánica del agua.')]
for idx,(cx,label,desc) in enumerate(items):
    cy=(315-247)*S
    radius=12.5*S
    color=[GREEN,TEAL,BLUE][idx]
    c.setStrokeColor(HexColor('#D5E4D6')); c.setLineWidth(5.0); c.circle(cx*S,cy,radius,fill=0,stroke=1)
    c.setStrokeColor(color); c.arc((cx-12.5)*S,cy-radius,(cx+12.5)*S,cy+radius,30,290)
    c.setFillColor(DEEP); c.setFont('Helvetica-Bold',8.2); c.drawCentredString(cx*S,cy-2.8,label)
    para_top(desc,cx-17,262,34,5.7,6.3,TEXT,'center')
line_text(86,277.3,'Compara arriba/abajo y antes/después del tratamiento; repite en varias fechas.',5.2,MID,True,'center')

# Replace the template's lower illustration with a sourced polluted-river photo and use the footer for credits.
box_top(27,286,118,24,PALE,PALE,1.5)
line_text(86,291.5,'FUENTES CONSULTADAS',6.4,DEEP,True,'center')
para_top('SEMARNAT (2022), <link href="https://www.gob.mx/semarnat/prensa/se-publica-nom-001-semarnat-2021-que-establece-limites-de-contaminantes-en-descargas-de-aguas-residuales" color="#557F50">divulgación NOM-001</link>; Colegio de Ingenieros Civiles de México (2022), <link href="https://www.eluniversal.com.mx/opinion/colegio-de-ingenieros-civiles-de-mexico/la-calidad-de-las-aguas-tratadas-en-mexico/" color="#557F50">análisis de aguas tratadas</link>.<br/>DOF (2025), <link href="https://dof.gob.mx/nota_detalle.php?codigo=5775799&amp;fecha=11%2F12%2F2025" color="#557F50">Ley General de Aguas</link>; SEMARNAT, <link href="https://dof.gob.mx/normasOficiales/9041/semarnat/semarnat.html" color="#557F50">NOM-001</link>.<br/>Foto de río contaminado: Collab Media / <link href="https://www.pexels.com/photo/plastic-waste-on-a-riverbank-15060365/" color="#557F50">Pexels</link>; río restaurado: <link href="https://ecology.wa.gov/ecologys-work-near-you/river-basins-groundwater/puget-sound/helping-puget-sound/riparian-restoration/riparian-education" color="#557F50">WA Ecology / Port of Tacoma</link>.',
        30,294,112,5.0,6.0,MUTED,'center')

c.save()
print(OUT)
