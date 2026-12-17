from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Demanda_Energetica_Refrigeracion_Compilado.pdf'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV', FONT))
pdfmetrics.registerFont(TTFont('DVB', BOLD))

# Palette: deep blue for electricity, ice blue for cooling, amber for heat.
DEEP = HexColor('#153B56')
BLUE = HexColor('#287C9C')
ICE = HexColor('#70C9D8')
PALE = HexColor('#EAF5F8')
PALE2 = HexColor('#F5F9FA')
AMBER = HexColor('#F2B84B')
INK = HexColor('#263B49')
MUTED = HexColor('#5D7480')
WHITE = white


def style(name, size, leading, color=INK, font='DV', align=TA_LEFT, **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=leading,
                          textColor=color, alignment=align, **kw)


def para(c, text, x, top, width, st, max_height=1000):
    p = Paragraph(text, st)
    _, h = p.wrap(width, max_height)
    p.drawOn(c, x, top - h)
    return top - h


def rounded(c, x, y, w, h, fill, stroke=None, r=10):
    c.setFillColor(fill)
    c.setStrokeColor(stroke or fill)
    c.roundRect(x, y, w, h, r, fill=1, stroke=bool(stroke))


def centered_para(c, text, x, top, width, st):
    return para(c, text, x, top, width, st)


def draw_fishbone(c):
    W, H = 864, 560
    c.setPageSize((W, H))
    c.setFillColor(PALE2); c.rect(0, 0, W, H, fill=1, stroke=0)
    rounded(c, 22, 18, W-44, H-36, WHITE, HexColor('#D8E8ED'), 18)
    c.setFillColor(ICE); c.roundRect(22, H-24, W-44, 6, 3, fill=1, stroke=0)

    c.setFillColor(BLUE); c.setFont('DVB', 15)
    c.drawCentredString(W/2, H-62, 'AUMENTO DE LA DEMANDA ENERGÉTICA')
    c.setFillColor(DEEP); c.setFont('DVB', 15)
    c.drawCentredString(W/2, H-83, 'PARA LA REFRIGERACIÓN')
    c.setFillColor(MUTED); c.setFont('DVB', 7.6)
    c.drawCentredString(W/2, H-101, 'DIAGRAMA DE CAUSA Y EFECTO · EDIFICIOS, HOGARES Y COMERCIOS')

    c.setFillColor(DEEP); c.setFont('DVB', 8)
    c.drawString(42, 438, 'FACTORES QUE AUMENTAN LA NECESIDAD DE ENFRIAR')
    c.drawString(42, 83, 'MEDIDAS PARA REDUCIR EL CONSUMO SIN PERDER CONFORT')

    top_cards = [
        ('MÁS DÍAS Y HORAS DE CALOR', 'Temperaturas altas y temporadas cálidas más largas elevan las horas de uso de aire acondicionado.'),
        ('MÁS EQUIPOS EN USO', 'El crecimiento urbano y el mayor acceso a refrigeración aumentan la cantidad de equipos conectados.'),
        ('EDIFICIOS QUE GANAN CALOR', 'Techos expuestos, poca sombra y filtraciones hacen que los equipos trabajen por más tiempo.'),
    ]
    bottom_cards = [
        ('EQUIPOS EFICIENTES', 'Elegir equipos eficientes y bien dimensionados; limpiar filtros y dar mantenimiento periódico.'),
        ('DISEÑO PASIVO', 'Usar sombra exterior, aislamiento, techos reflectantes y ventilación cuando el clima lo permita.'),
        ('GESTIÓN DE LA DEMANDA', 'Programar el enfriamiento, evitar picos simultáneos y aprovechar electricidad de menor impacto.'),
    ]
    card_xs = [42, 254, 466]
    cw, top_y, th = 190, 328, 100
    by, bh = 108, 112
    for i, (title, body) in enumerate(top_cards):
        x = card_xs[i]
        rounded(c, x, top_y, cw, th, PALE, HexColor('#C9E2E9'), 9)
        c.setFillColor(BLUE if i != 1 else DEEP)
        c.roundRect(x, top_y+th-7, cw, 7, 3, fill=1, stroke=0)
        c.setFillColor(DEEP); c.setFont('DVB', 8.0)
        c.drawCentredString(x+cw/2, top_y+th-25, title)
        para(c, body, x+11, top_y+th-36, cw-22, style('fish_top'+str(i), 7.0, 9.2, MUTED))
    for i, (title, body) in enumerate(bottom_cards):
        x = card_xs[i]
        rounded(c, x, by, cw, bh, HexColor('#FBFCF8'), HexColor('#E6D9B6'), 9)
        c.setFillColor(AMBER)
        c.roundRect(x, by+bh-7, cw, 7, 3, fill=1, stroke=0)
        c.setFillColor(DEEP); c.setFont('DVB', 8.0)
        c.drawCentredString(x+cw/2, by+bh-25, title)
        para(c, body, x+11, by+bh-36, cw-22, style('fish_bottom'+str(i), 7.0, 9.2, MUTED))

    # Fishbone spine and three cause/response branches.
    spine_y = 278
    c.setStrokeColor(DEEP); c.setLineWidth(3.0)
    c.line(40, spine_y, 735, spine_y)
    for i, x in enumerate([180, 390, 600]):
        c.setStrokeColor(BLUE); c.setLineWidth(2.0)
        c.line(card_xs[i]+cw/2, top_y, x, spine_y+1)
        c.setStrokeColor(AMBER); c.setLineWidth(2.0)
        c.line(card_xs[i]+cw/2, by+bh, x, spine_y-1)
        c.setFillColor(ICE); c.circle(x, spine_y, 3, fill=1, stroke=0)
    # Arrow-shaped head with the central effect.
    c.setFillColor(DEEP)
    p = c.beginPath(); p.moveTo(728, 236); p.lineTo(785, 236); p.lineTo(839, spine_y)
    p.lineTo(785, 320); p.lineTo(728, 320); p.close(); c.drawPath(p, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('DVB', 7)
    c.drawCentredString(783, 292, 'EFECTO')
    centered_para(c, 'MÁS CONSUMO Y PICO DE DEMANDA', 746, 280, 75,
                  style('effect', 7, 9, WHITE, 'DVB', TA_CENTER))
    # Tail accent and page bookmark.
    c.setFillColor(BLUE)
    p = c.beginPath(); p.moveTo(40, 278); p.lineTo(21, 294); p.lineTo(21, 262); p.close(); c.drawPath(p, fill=1, stroke=0)
    c.bookmarkPage('diagrama'); c.addOutlineEntry('Diagrama de causa y efecto', 'diagrama', 0, False)
    c.showPage()


def draw_infographic(c):
    W, H = 480, 1008
    c.setPageSize((W, H))
    c.setFillColor(HexColor('#E4F2F5')); c.rect(0, 0, W, H, fill=1, stroke=0)
    # Hero panel.
    c.setFillColor(DEEP); c.rect(0, 815, W, H-815, fill=1, stroke=0)
    c.setFillColor(ICE); c.rect(0, H-7, W, 7, fill=1, stroke=0)
    c.setFillColor(ICE); c.setFont('DVB', 8)
    c.drawString(28, 966, 'ENERGÍA · CONFORT · CLIMA')
    c.setFillColor(WHITE); c.setFont('DVB', 18)
    c.drawString(28, 931, 'ENFRIAR MEJOR,')
    c.drawString(28, 907, 'CON MENOS ENERGÍA')
    c.setFillColor(HexColor('#D7EAF0')); c.setFont('DV', 8)
    c.drawString(28, 884, 'El reto de la demanda energética para la refrigeración')
    # Stylized cooling unit and airflow icon.
    rounded(c, 334, 888, 112, 67, HexColor('#EAF6F8'), HexColor('#75B9C8'), 9)
    c.setStrokeColor(BLUE); c.setLineWidth(1.6)
    c.roundRect(344, 914, 92, 28, 4, fill=0, stroke=1)
    c.setFillColor(ICE); c.circle(361, 928, 9, fill=1, stroke=0)
    c.setStrokeColor(DEEP); c.setLineWidth(1)
    for a in [0, 60, 120]:
        import math
        ang=math.radians(a)
        c.line(361-7*math.cos(ang),928-7*math.sin(ang),361+7*math.cos(ang),928+7*math.sin(ang))
    c.setStrokeColor(BLUE); c.setLineWidth(1.2)
    for yy in [906, 901, 896]:
        c.line(350, yy, 430, yy)
    c.setFillColor(AMBER); c.circle(421, 949, 5, fill=1, stroke=0)

    # Lead / issue statement.
    rounded(c, 26, 741, 428, 58, WHITE, HexColor('#C9E2E9'), 11)
    c.setFillColor(BLUE); c.setFont('DVB', 8)
    c.drawString(42, 781, 'EL RETO')
    para(c, 'En los días más calurosos crecen las horas de uso de aire acondicionado y refrigeración. La demanda suele concentrarse cuando hogares y comercios necesitan enfriar al mismo tiempo.',
         42, 770, 396, style('lead', 7.2, 9.2))

    # Four concise information cards in two rows.
    cards = [
        (28, 597, 206, 128, '¿POR QUÉ AUMENTA?',
         'Más días cálidos, ciudades que retienen calor y mayor acceso a equipos elevan la necesidad de enfriar. También cuentan la calidad del edificio y la eficiencia del aparato.'),
        (246, 597, 206, 128, 'IMPACTO EN LA RED',
         'El uso simultáneo puede elevar la demanda máxima y las facturas. Las emisiones asociadas dependen de cómo se genere la electricidad; el calor expulsado también puede agravar el ambiente urbano.'),
        (28, 454, 206, 128, 'EQUIPOS Y USO',
         'Elige un equipo eficiente y del tamaño adecuado. Mantén limpios filtros y serpentines, sella fugas de aire y usa una temperatura confortable, sin forzar el enfriamiento.'),
        (246, 454, 206, 128, 'EDIFICIOS MÁS FRESCOS',
         'Sombra exterior, aislamiento, techos reflectantes y árboles reducen la ganancia de calor. Ventila cuando el aire exterior sea más fresco y seguro.'),
    ]
    for i,(x,y,w,h,title,body) in enumerate(cards):
        rounded(c,x,y,w,h,HexColor('#FAFCF8'),HexColor('#D5E7E6'),10)
        c.setFillColor(BLUE if i%2==0 else DEEP); c.roundRect(x,y+h-6,w,6,3,fill=1,stroke=0)
        c.setFillColor(DEEP); c.setFont('DVB',7.5); c.drawString(x+12,y+h-23,title)
        para(c,body,x+12,y+h-34,w-24,style('card'+str(i),6.7,8.6))

    # Three action blocks.
    rounded(c,28,249,424,188,WHITE,HexColor('#C9E2E9'),11)
    c.setFillColor(DEEP); c.setFont('DVB',8); c.drawString(42,418,'TRES ACCIONES QUE SE COMPLEMENTAN')
    actions=[
        ('1','REDUCIR LA CARGA DE CALOR','Aislar, sombrear y aprovechar el diseño pasivo antes de depender solo del equipo.'),
        ('2','USAR LA REFRIGERACIÓN CON EFICIENCIA','Dimensionar, mantener y ajustar horarios y controles para evitar consumo innecesario.'),
        ('3','GESTIONAR LA DEMANDA','Desplazar usos flexibles fuera de las horas pico y sumar electricidad de menor emisión cuando sea posible.'),
    ]
    yy=392
    for n,title,body in actions:
        c.setFillColor(AMBER); c.circle(53,yy-5,10,fill=1,stroke=0)
        c.setFillColor(DEEP); c.setFont('DVB',7); c.drawCentredString(53,yy-7.5,n)
        c.setFillColor(BLUE); c.setFont('DVB',6.8); c.drawString(72,yy,title)
        yy=para(c,body,72,yy-7,355,style('action'+n,6.4,8.1,MUTED))-12

    # Indicators.
    rounded(c,28,86,424,148,HexColor('#F9FCF8'),HexColor('#D5E7E6'),11)
    c.setFillColor(DEEP); c.setFont('DVB',7.4); c.drawCentredString(W/2,215,'¿CÓMO SABER SI MEJORAMOS?')
    indicators=[('kWh','energía usada'),('kW pico','demanda máxima'),('°C','confort interior')]
    for i,(metric,label) in enumerate(indicators):
        cx=98+i*142
        c.setStrokeColor([BLUE,ICE,AMBER][i]); c.setLineWidth(4)
        c.circle(cx,160,33,fill=0,stroke=1)
        c.setFillColor(DEEP); c.setFont('DVB',8); c.drawCentredString(cx,158,metric)
        c.setFillColor(MUTED); c.setFont('DV',5.8); c.drawCentredString(cx,119,label)
    c.setFillColor(MUTED); c.setFont('DV',5.8)
    c.drawCentredString(W/2,99,'Compara periodos similares y conserva condiciones seguras de confort.')
    # Source strip.
    c.setFillColor(DEEP); c.rect(0,0,W,68,fill=1,stroke=0)
    c.setFillColor(ICE); c.setFont('DVB',6.7); c.drawString(28,51,'FUENTES PARA PROFUNDIZAR')
    para(c,'IEA, <i>The Future of Cooling</i> (2018) · UNEP, <i>Global Cooling Watch</i> (2023) · México, NOM-023-ENER-2018.',
         28,42,424,style('sources_poster',5.6,7.0,HexColor('#E2EFF2')))
    c.bookmarkPage('infografia'); c.addOutlineEntry('Infografía: enfriar mejor con menos energía', 'infografia', 0, False)
    c.showPage()


def draw_essay(c):
    W,H=letter
    c.setPageSize((W,H))
    c.setFillColor(HexColor('#FCFDFD')); c.rect(0,0,W,H,fill=1,stroke=0)
    # Header.
    c.setFillColor(DEEP); c.rect(0,H-112,W,112,fill=1,stroke=0)
    c.setFillColor(ICE); c.rect(0,H-6,W,6,fill=1,stroke=0)
    c.setFillColor(ICE); c.roundRect(38,H-37,130,18,9,fill=1,stroke=0)
    c.setFillColor(DEEP); c.setFont('DVB',7.6); c.drawCentredString(103,H-31,'DIVULGACIÓN CIENTÍFICA')
    c.setFillColor(WHITE); c.setFont('DVB',17.5)
    c.drawString(38,H-67,'Enfriar mejor,')
    c.drawString(38,H-90,'con menos energía')
    c.setFillColor(HexColor('#D7EAF0')); c.setFont('DV',8)
    c.drawRightString(W-38,H-105,'Elaboración: 16 de diciembre de 2026  |  Autor(a): __________________')

    x=42; full=W-84; y=H-128
    rounded(c,x,y-59,full,53,PALE,HexColor('#C9E2E9'),9)
    c.setFillColor(BLUE); c.setFont('DVB',8.1); c.drawString(x+11,y-20,'RESUMEN')
    abstract=('El aumento de la demanda energética para refrigeración se relaciona con más días de calor, urbanización y acceso a equipos. Enfriar es importante para la salud y el trabajo, pero hacerlo con aparatos ineficientes y edificios que acumulan calor eleva el consumo, especialmente en horas pico. La eficiencia, el diseño pasivo y una red eléctrica más limpia ayudan a reducir el impacto sin renunciar al confort.')
    para(c,abstract,x+11,y-24,full-22,style('abstract',7.35,9.0))
    colgap=18; colw=(full-colgap)/2; leftx=x; rightx=x+colw+colgap; top=y-69
    hstyle=style('essay_h',9.8,11.6,BLUE,'DVB',spaceAfter=3)
    bstyle=style('essay_body',8.0,10.5,INK,spaceAfter=4)
    biblio=style('essay_refs',6.0,7.2,INK)

    def heading(text,xx,yy):
        c.setFillColor(ICE); c.roundRect(xx,yy-9,3,7,1.4,fill=1,stroke=0)
        return para(c,text,xx+7,yy,colw-7,hstyle)

    left=top
    left=heading('¿Por qué crece la demanda?',leftx,left)-2
    left=para(c,'Las temperaturas más altas y las olas de calor prolongadas aumentan la necesidad de enfriar casas, escuelas, hospitales, oficinas y comercios. A esto se suman la urbanización, el crecimiento de la población y el mayor acceso a aparatos de aire acondicionado y refrigeración. El resultado no es igual en todas partes: depende del clima, los ingresos, el tipo de vivienda y la disponibilidad de electricidad.',leftx,left,colw,bstyle)-3
    left=heading('Un consumo concentrado',leftx,left)-2
    left=para(c,'En una tarde calurosa, muchos equipos pueden funcionar al mismo tiempo. Esa coincidencia eleva la demanda máxima de la red, obliga a disponer de más capacidad eléctrica y puede encarecer el servicio. El efecto climático depende de la mezcla de generación: cuando se quema más combustible para atender el pico, aumentan las emisiones. Por eso importa no solo cuánta energía usamos, sino cuándo y cómo se produce.',leftx,left,colw,bstyle)-3
    left=heading('Edificios y equipos cuentan',leftx,left)-2
    left=para(c,'Un techo expuesto al sol, ventanas sin sombra o filtraciones de aire hacen que el calor entre y el equipo trabaje por más tiempo. Un aparato sobredimensionado, sucio o mal instalado también puede consumir de más. Elegir un modelo eficiente y del tamaño adecuado, mantener filtros y serpentines limpios y sellar fugas mejora el rendimiento. Una temperatura moderada y cómoda evita enfriar más de lo necesario.',leftx,left,colw,bstyle)-3

    right=top
    right=heading('Diseñar para necesitar menos',rightx,right)-2
    right=para(c,'La refrigeración pasiva reduce la carga antes de encender el compresor. Aleros, persianas exteriores, árboles, aislamiento en techos y superficies reflectantes limitan la entrada de calor. La ventilación natural puede ayudar cuando el aire exterior está más fresco y la calidad del aire lo permite. Estas medidas benefician también a quienes no tienen aire acondicionado y reducen la exposición al calor extremo.',rightx,right,colw,bstyle)-3
    right=heading('Refrigerantes: otro impacto',rightx,right)-2
    right=para(c,'Los equipos contienen refrigerantes que deben permanecer dentro de un circuito cerrado. Una fuga puede causar un impacto climático directo, distinto del asociado a la electricidad consumida. La instalación y reparación por personal capacitado, la detección de fugas y la recuperación adecuada del refrigerante al final de la vida útil ayudan a evitar emisiones y a mantener el funcionamiento seguro.',rightx,right,colw,bstyle)-3
    right=heading('Una respuesta coordinada',rightx,right)-2
    right=para(c,'Hogares y comercios pueden mejorar el mantenimiento y evitar usos innecesarios; arquitectos y propietarios pueden priorizar sombra y aislamiento; empresas eléctricas pueden ofrecer programas de respuesta a la demanda para mover usos flexibles fuera de las horas pico. Las normas de eficiencia y el etiquetado ayudan a comparar equipos. En México, la NOM-023-ENER-2018 establece requisitos de eficiencia para determinados acondicionadores de aire tipo dividido.',rightx,right,colw,bstyle)-3
    right=heading('Conclusión',rightx,right)-2
    right=para(c,'La necesidad de enfriar seguirá siendo esencial para la salud y la productividad en un mundo más cálido. El reto es ampliar el acceso a una refrigeración segura sin disparar el consumo: edificios que ganen menos calor, aparatos eficientes, mantenimiento y electricidad de menor emisión permiten acercar confort y acción climática.',rightx,right,colw,bstyle)-3

    # Thin column divider and source panel at the foot.
    foot_y=53
    c.setStrokeColor(HexColor('#D4E5EA')); c.setLineWidth(.65)
    c.line(leftx+colw+colgap/2,top+2,leftx+colw+colgap/2,foot_y+66)
    c.line(x,foot_y+62,W-x,foot_y+62)
    c.setFillColor(DEEP); c.setFont('DVB',6.8)
    c.drawString(x,foot_y+50,'FUENTES')
    refs=('International Energy Agency. <i>The Future of Cooling</i> (2018). '
          '<link href="https://www.iea.org/reports/the-future-of-cooling" color="#287C9C">iea.org/reports/the-future-of-cooling</link>. '
          'UNEP. <i>Global Cooling Watch</i> (2023). '
          '<link href="https://www.unep.org/resources/global-cooling-watch-2023" color="#287C9C">unep.org/resources/global-cooling-watch-2023</link>. '
          'Diario Oficial de la Federación. NOM-023-ENER-2018, eficiencia energética de acondicionadores de aire tipo dividido.')
    para(c,refs,x,foot_y+42,full,biblio)
    c.setFillColor(MUTED); c.setFont('DV',6.1)
    c.drawRightString(W-x,26,'Divulgación científica escolar · Energía y refrigeración')
    c.bookmarkPage('ensayo'); c.addOutlineEntry('Ensayo de divulgación científica', 'ensayo', 0, False)
    c.showPage()


def build():
    c=canvas.Canvas(str(OUT), pagesize=(864,560), pageCompression=1)
    c.setTitle('Aumento de la demanda energética para la refrigeración')
    c.setAuthor('Material de divulgación científica escolar')
    draw_fishbone(c)
    draw_infographic(c)
    draw_essay(c)
    c.save()
    print(OUT)

if __name__ == '__main__':
    build()
