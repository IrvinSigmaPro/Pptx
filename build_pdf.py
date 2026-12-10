# -*- coding: utf-8 -*-
"""PDF imprimible de la tarea (informe) + imagen del diagrama de árbol con PIL."""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image as RLImage, PageBreak, NextPageTemplate, HRFlowable, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_PDF = os.path.join(ROOT, "Tarea_Huella_Hidrica_Carbono_y_Deforestacion_Papantla.pdf")
TREE_PNG = os.path.join(ROOT, "_assets", "diagrama_arbol_papantla.png")
os.makedirs(os.path.dirname(TREE_PNG), exist_ok=True)

TTF = "/usr/share/fonts/truetype/dejavu/"
def F(sz, bold=False):
    return ImageFont.truetype(TTF + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)

# ---------------- Imagen del diagrama de árbol ----------------
# Infografía completa para imprimir en una hoja horizontal: los datos y explicaciones
# quedan dentro de cada parte del árbol, con pequeños dibujos hechos a mano en PIL.
W, H = 2400, 1600
img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)
GREEN = (27, 122, 77); GREEN_D = (15, 92, 56); GREEN_L = (227, 242, 233)
BROWN = (122, 74, 33); BROWN_L = (245, 232, 216); INK = (20, 43, 30); INK2 = (46, 68, 58); MUTED = (91, 107, 98)
GOLD = (212, 157, 53); BLUE = (47, 130, 177); SKY = (226, 241, 248); RED = (185, 89, 64)

def box(x, y, w, h, fill, outline, width=4, radius=22):
    d.rounded_rectangle([x, y, x+w, y+h], radius=radius, fill=fill, outline=outline, width=width)
def centered(cx, y, text, size=30, color=INK, bold=True):
    f=F(size,bold); tw=d.textlength(text,font=f); d.text((cx-tw/2,y),text,font=f,fill=color)
def wrapped(x, y, text, maxw, size=24, color=INK2, bold=False, linegap=7, maxlines=3):
    f=F(size,bold); words=text.split(); lines=[]; cur=''
    for word in words:
        trial=(cur+' '+word).strip()
        if d.textlength(trial,font=f) <= maxw or not cur: cur=trial
        else: lines.append(cur); cur=word
    if cur: lines.append(cur)
    lines=lines[:maxlines]
    for i,line in enumerate(lines): d.text((x,y+i*(size+linegap)),line,font=f,fill=color)
    return len(lines)*(size+linegap)
def icon(kind, cx, cy, s=78):
    # Doodles vectoriales sencillos, como ilustraciones escolares.
    q=GREEN_D; sw=max(4,int(s/15))
    def ln(points, fill=q, width=sw): d.line(points,fill=fill,width=width,joint="curve")
    if kind in ("tree","sapling","forest"):
        ln([(cx,cy+s*.45),(cx,cy-s*.05)],BROWN,sw)
        d.ellipse([cx-s*.38,cy-s*.52,cx-s*.02,cy-s*.12],fill=GREEN_L,outline=q,width=sw)
        d.ellipse([cx-s*.03,cy-s*.62,cx+s*.36,cy-s*.18],fill=GREEN_L,outline=q,width=sw)
        if kind=="forest":
            ln([(cx-s*.25,cy+s*.4),(cx-s*.25,cy+s*.03)],BROWN,sw)
            d.ellipse([cx-s*.48,cy-s*.1,cx-s*.03,cy+s*.23],fill=GREEN_L,outline=q,width=sw)
            ln([(cx+s*.25,cy+s*.4),(cx+s*.25,cy+s*.03)],BROWN,sw)
            d.ellipse([cx+s*.02,cy-s*.1,cx+s*.47,cy+s*.23],fill=GREEN_L,outline=q,width=sw)
    elif kind in ("leaf","vanilla"):
        ln([(cx-s*.38,cy+s*.32),(cx+s*.35,cy-s*.35)],GREEN_D,sw)
        for px,py,sgn in [(-.2,.16,1),(.0,-.02,-1),(.2,-.22,1)]:
            x=cx+px*s; y=cy+py*s
            d.ellipse([x-s*.23,y-s*.12,x+s*.05,y+s*.12],fill=GREEN_L,outline=q,width=sw)
        if kind=="vanilla":
            d.ellipse([cx+s*.19,cy+s*.1,cx+s*.34,cy+s*.33],fill=(250,233,164),outline=GOLD,width=sw//2)
    elif kind=="cow":
        d.rounded_rectangle([cx-s*.38,cy-s*.18,cx+s*.20,cy+s*.18],radius=8,fill=(255,255,255),outline=BROWN,width=sw)
        d.ellipse([cx+s*.12,cy-s*.25,cx+s*.4,cy+s*.06],fill=(255,255,255),outline=BROWN,width=sw)
        for dx in [-.25,.08]: ln([(cx+dx*s,cy+s*.17),(cx+dx*s,cy+s*.43)],BROWN,sw)
        ln([(cx+s*.35,cy-s*.18),(cx+s*.44,cy-s*.3)],BROWN,sw)
        d.ellipse([cx-s*.17,cy-s*.1,cx-s*.06,cy+s*.01],fill=BROWN)
    elif kind=="field":
        for j in range(3):
            yy=cy-s*.22+j*s*.22
            ln([(cx-s*.4,yy),(cx+s*.4,yy-s*.1)],GREEN,sw)
            for k in range(3):
                xx=cx-s*.25+k*s*.25
                ln([(xx,yy),(xx,yy-s*.12)],GREEN_D,max(3,sw-1))
    elif kind=="saw":
        d.polygon([(cx-s*.40,cy-s*.24),(cx+s*.30,cy-s*.24),(cx+s*.40,cy),(cx-s*.30,cy)],fill=(238,238,230),outline=BROWN)
        ln([(cx-s*.38,cy-s*.22),(cx-s*.28,cy-s*.33),(cx-s*.18,cy-s*.22),(cx-s*.08,cy-s*.33),(cx+s*.02,cy-s*.22),(cx+s*.12,cy-s*.33),(cx+s*.25,cy-s*.22)],BROWN,max(3,sw-1))
        d.ellipse([cx+s*.16,cy-s*.08,cx+s*.46,cy+s*.21],fill=BROWN_L,outline=BROWN,width=sw)
    elif kind=="house":
        d.rectangle([cx-s*.3,cy-s*.08,cx+s*.3,cy+s*.35],fill=(255,255,255),outline=BROWN,width=sw)
        d.polygon([(cx-s*.4,cy-s*.08),(cx,cy-s*.4),(cx+s*.4,cy-s*.08)],fill=BROWN_L,outline=BROWN)
        d.rectangle([cx-s*.08,cy+s*.12,cx+s*.08,cy+s*.35],outline=BROWN,width=max(3,sw-1))
    elif kind=="plan":
        d.rectangle([cx-s*.34,cy-s*.32,cx+s*.34,cy+s*.34],fill=(255,255,255),outline=BLUE,width=sw)
        for k in range(3): ln([(cx-s*.22,cy-s*.17+k*s*.2),(cx+s*.2,cy-s*.17+k*s*.2)],BLUE,max(3,sw-1))
    elif kind=="water":
        pts=[(cx,cy-s*.46),(cx-s*.34,cy+s*.02),(cx-s*.28,cy+s*.28),(cx,cy+s*.42),(cx+s*.28,cy+s*.28),(cx+s*.34,cy+s*.02),(cx,cy-s*.46)]
        d.polygon(pts,fill=SKY,outline=BLUE); d.arc([cx-s*.2,cy-s*.03,cx+s*.18,cy+s*.27],20,150,fill=BLUE,width=sw)
    elif kind=="soil":
        d.rectangle([cx-s*.4,cy-s*.18,cx+s*.4,cy+s*.36],fill=(226,202,165),outline=BROWN,width=sw)
        ln([(cx-s*.4,cy),(cx+s*.4,cy)],BROWN,sw)
        ln([(cx,cy-s*.18),(cx,cy-s*.43)],GREEN_D,sw)
        ln([(cx,cy-s*.05),(cx-s*.2,cy+s*.17)],BROWN,sw)
        ln([(cx,cy-s*.05),(cx+s*.19,cy+s*.17)],BROWN,sw)
    elif kind=="sun":
        d.ellipse([cx-s*.22,cy-s*.22,cx+s*.22,cy+s*.22],fill=(255,220,119),outline=GOLD,width=sw)
        for a in range(0,360,45):
            import math
            x1=cx+math.cos(math.radians(a))*s*.31; y1=cy+math.sin(math.radians(a))*s*.31
            x2=cx+math.cos(math.radians(a))*s*.47; y2=cy+math.sin(math.radians(a))*s*.47
            ln([(x1,y1),(x2,y2)],GOLD,max(3,sw-1))
    elif kind=="people":
        for dx in [-.22,.22]:
            d.ellipse([cx+dx*s-s*.10,cy-s*.36,cx+dx*s+s*.10,cy-s*.16],fill=(255,224,186),outline=BROWN,width=max(3,sw-1))
            ln([(cx+dx*s,cy-s*.15),(cx+dx*s,cy+s*.25)],BLUE,sw)
            ln([(cx+dx*s,cy),(cx+dx*s-s*.13,cy+s*.14)],BLUE,max(3,sw-1)); ln([(cx+dx*s,cy),(cx+dx*s+s*.13,cy+s*.14)],BLUE,max(3,sw-1))
    elif kind=="bars":
        d.line([(cx-s*.38,cy+s*.34),(cx+s*.38,cy+s*.34)],fill=BROWN,width=sw)
        for j,h in enumerate([.34,.55,.75]):
            xx=cx-s*.27+j*s*.26
            d.rectangle([xx,cy+s*.34-s*h,xx+s*.14,cy+s*.34],fill=[GREEN,BLUE,GOLD][j])
    elif kind=="bird":
        ln([(cx-s*.34,cy),(cx-s*.12,cy-s*.18),(cx,cy),(cx+s*.18,cy-s*.2),(cx+s*.34,cy)],GREEN_D,sw)
    elif kind=="grass":
        for dx in [-.22,0,.22]: ln([(cx+dx*s,cy+s*.32),(cx+dx*s-s*.1,cy-s*.12)],GREEN_D,sw); ln([(cx+dx*s,cy+s*.32),(cx+dx*s+s*.1,cy-s*.12)],GREEN_D,sw)

# Photos downloaded from web search; crop them into picture windows in the infographic.
PHOTO_VANILLA = os.path.join(ROOT, "_assets", "foto_vainilla_papantla.png")
PHOTO_FOREST = os.path.join(ROOT, "_assets", "foto_bosque_veracruz.jpg")
PHOTO_RESTORE = os.path.join(ROOT, "_assets", "foto_restauracion_veracruz.jpg")
PHOTO_LOSSMAP = os.path.join(ROOT, "_assets", "mapa_perdida_bosque_veracruz.jpg")
PHOTO_PASTURE = os.path.join(ROOT, "_assets", "foto_pastizal_veracruz.jpg")
PHOTO_CROPS = os.path.join(ROOT, "_assets", "foto_agricultura_veracruz.jpg")

def photo(path, x, y, w, h, outline=GREEN):
    from PIL import ImageOps, ImageDraw as ID
    source = Image.open(path).convert("RGB")
    thumb = ImageOps.fit(source, (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    mask = Image.new("L", (w, h), 0)
    ID.Draw(mask).rounded_rectangle([0, 0, w-1, h-1], radius=12, fill=255)
    img.paste(thumb, (x, y), mask)
    d.rounded_rectangle([x, y, x+w, y+h], radius=12, outline=outline, width=4)

# Title and legend are part of the printable diagram itself.
centered(W//2, 20, "Diagrama de árbol", size=54, color=INK)
centered(W//2, 88, "Deterioro ambiental local por deforestación en Papantla", size=34, color=INK2, bold=False)
centered(W//2, 136, "Raíces: causas   •   Tronco: problema   •   Ramas: efectos   •   Copa: soluciones", size=27, color=MUTED, bold=False)
# Copa: solutions, concise detail stays inside each card.
centered(170, 205, "COPA", 30, GREEN_D)
solutions=[(PHOTO_FOREST,"Reforestación nativa","Recuperar laderas y riberas"),(PHOTO_VANILLA,"Vainilla bajo sombra","Árboles + cultivo local"),(PHOTO_PASTURE,"Potreros con árboles","Silvopastoreo y suelo vivo")]
for i,(pic,title,detail) in enumerate(solutions):
    x=390+i*550; box(x,185,520,150,GREEN_L,GREEN)
    photo(pic,x+18,198,165,124)
    centered(x+345,210,title,27,GREEN_D)
    centered(x+345,260,detail,21,INK2,False)
# Trunk, with locality data.
box(900,425,600,230,BROWN,BROWN)
centered(1200,438,"DEFORESTACIÓN",39,(255,255,255))
centered(1200,484,"EN PAPANTLA",39,(255,255,255))
centered(1200,533,"Solo queda cerca del 9% de bosque",24,(255,232,206),False)
centered(1200,565,"≈ 13 000 ha de bosque natural (2020)",21,(255,232,206),False)
centered(1200,598,"58% agricultura  •  32% pastizales",22,(255,232,206),False)
centered(1200,628,"(INEGI / Global Forest Watch)",17,(255,232,206),False)
d.line([1200,335,1200,425],fill=BROWN,width=9)
d.line([1200,655,1200,1055],fill=BROWN,width=9)
# Consequences: six branches, each one has an illustration and an in-diagram explanation.
centered(390,335,"RAMAS: CONSECUENCIAS",28,GREEN_D)
centered(2010,335,"RAMAS: CONSECUENCIAS",28,GREEN_D)
left=[("bird","Biodiversidad","Se pierden plantas, animales y polinizadores.",None),("soil","Suelo y erosión","La lluvia arrastra tierra fértil sin raíces.",None),("water","Agua","Menos retención; sequías y más inundaciones.",None)]
right=[("sun","Clima local","Menos sombra; más calor y CO₂ liberado.",PHOTO_LOSSMAP),("people","Comunidad","Afecta la vida totonaca, salud y El Tajín.",PHOTO_RESTORE),("bars","Economía","Riesgo para cultivos, pesca e ingresos.",None)]
for i,(ic,title,detail,pic) in enumerate(left):
    y=380+i*205; box(55,y,670,165,(255,255,255),GREEN)
    if pic:
        photo(pic,72,y+17,150,130)
        tx=245; mw=450
    else:
        icon(ic,130,y+82,76); tx=190; mw=500
    wrapped(tx,y+32,title,mw,29,INK,True,4,1); wrapped(tx,y+80,detail,mw,23,INK2,False,5,2)
    d.line([725,y+82,900,535],fill=GREEN,width=4)
for i,(ic,title,detail,pic) in enumerate(right):
    y=380+i*205; box(1675,y,670,165,(255,255,255),GREEN)
    if pic:
        photo(pic,1692,y+17,150,130)
        tx=1865; mw=450
    else:
        icon(ic,1750,y+82,76); tx=1810; mw=500
    wrapped(tx,y+32,title,mw,29,INK,True,4,1); wrapped(tx,y+80,detail,mw,23,INK2,False,5,2)
    d.line([1500,535,1675,y+82],fill=GREEN,width=4)
# Soil / causes. The explanatory detail is inside each root card.
d.line([55,1055,2345,1055],fill=BROWN,width=7)
centered(155,1060,"SUELO",25,BROWN)
centered(950,1090,"RAÍCES: CAUSAS",29,BROWN)
roots=[("cow","Ganadería extensiva","Los potreros reemplazan la selva.",PHOTO_PASTURE),("field","Agricultura temporal","Maíz y otros cultivos avanzan.",PHOTO_CROPS),("saw","Tala y leña","Corta árboles y fragmenta el bosque.",None),("house","Caminos y casas","Abren nuevas áreas de vegetación.",None),("plan","Sin ordenamiento","Faltan reglas y opciones sostenibles.",None)]
for i,(ic,title,detail,pic) in enumerate(roots):
    x=45+i*465; box(x,1140,445,270,BROWN_L,BROWN)
    if pic:
        centered(x+222,1165,title,23,BROWN)
        wrapped(x+22,1202,detail,400,20,INK2,False,4,2)
        photo(pic,x+25,1260,395,130,outline=BROWN)
    else:
        icon(ic,x+78,1240,78)
        centered(x+280,1170,title,24,BROWN)
        # Short lines are deliberately wrapped within every cause card.
        wrapped(x+145,1230,detail,270,21,INK2,False,5,3)
    d.line([x+222,1055,x+222,1140],fill=BROWN,width=4)
# A brief local indicator and a practical action are still within the diagram canvas.
centered(W//2,1450,"En Veracruz (2001–2018): 239 768 ha deforestadas; la mayoría pasó a praderas y agricultura.",21,MUTED,False)
centered(W//2,1510,"Imágenes: Diario Plaza Mayor • Mongabay • SAGE Journals • Mexico News Daily • La Crónica de Hoy • ENDESU.",17,MUTED,False)
img.save(TREE_PNG)
print("Árbol:", TREE_PNG, img.size)

# ---------------- PDF ----------------
try:
    pdfmetrics.registerFont(TTFont("DVS", TTF + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVSB", TTF + "DejaVuSans-Bold.ttf"))
    HAS_FONT = True
except Exception as e:
    print("font fallback:", e); HAS_FONT = False
FN = "DVS" if HAS_FONT else "Helvetica"
FNB = "DVSB" if HAS_FONT else "Helvetica-Bold"

C_GREEN = HexColor("#1B7A4D"); C_GREEN_D = HexColor("#0F5C38"); C_BLUE = HexColor("#1E6FB8")
C_BROWN = HexColor("#7A4A21"); C_INK = HexColor("#142B1E"); C_MUTED = HexColor("#5B6B62")
C_BG = HexColor("#F7FAF5"); C_LINE = HexColor("#C9D6CD")

ss = getSampleStyleSheet()
sTitle = ParagraphStyle("Title2", parent=ss["Title"], fontName=FNB, fontSize=26, leading=30, textColor=C_INK, alignment=TA_LEFT, spaceAfter=4)
sH1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName=FNB, fontSize=16, leading=19, textColor=C_GREEN_D, spaceBefore=14, spaceAfter=6, keepWithNext=True)
sH2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName=FNB, fontSize=12, leading=15, textColor=C_INK, spaceBefore=10, spaceAfter=4, keepWithNext=True)
sBody = ParagraphStyle("Body", parent=ss["BodyText"], fontName=FN, fontSize=10, leading=14, textColor=HexColor("#2E443A"), alignment=TA_JUSTIFY, spaceAfter=5)
sBullet = ParagraphStyle("Bullet", parent=sBody, alignment=TA_LEFT, leftIndent=14, bulletIndent=4, spaceAfter=3)
sSmall = ParagraphStyle("Small", parent=sBody, fontSize=8.5, leading=11.5, textColor=C_MUTED, alignment=TA_LEFT)
sCell = ParagraphStyle("Cell", parent=sBody, fontSize=8.5, leading=11, alignment=TA_LEFT, spaceAfter=0)
sCellB = ParagraphStyle("CellB", parent=sCell, fontName=FNB, textColor=C_INK)
sCellW = ParagraphStyle("CellW", parent=sCell, fontName=FNB, textColor=white)

# Sin encabezado ni pie de pagina (hoja limpia para imprimir)

doc = BaseDocTemplate(OUT_PDF, title="Huella hídrica, huella de carbono y deforestación en Papantla", author="Trabajo escolar")
portrait_frame = Frame(15*mm, 12*mm, A4[0]-30*mm, A4[1]-26*mm, id="portrait_frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
land = landscape(A4)
land_frame = Frame(10*mm, 10*mm, land[0]-20*mm, land[1]-20*mm, id="landscape_frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="portrait", frames=[portrait_frame], pagesize=A4), PageTemplate(id="landscape", frames=[land_frame], pagesize=land)])
story = []
def P(text, style=sBody): story.append(Paragraph(text, style))
def B(text): story.append(Paragraph(text, sBullet, bulletText="•"))
def SP(h=4): story.append(Spacer(1, h))

P("Huella hídrica y huella de carbono", sTitle)
P("Cómo se calculan en una plataforma digital + diagrama de árbol del deterioro ambiental local por deforestación en Papantla, Veracruz", ParagraphStyle("sub", parent=sBody, fontSize=12, leading=16, textColor=C_MUTED))
story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=6, spaceBefore=4))
P("<b>Tarea 2.-</b> Investiga y ejercita en una plataforma digital cómo se calcula la huella hídrica y de carbono. &nbsp; <b>Tarea 3.-</b> Desarrolla un diagrama de árbol relacionado con el deterioro ambiental a nivel local, considerando la deforestación en Papantla.", sBody)
SP(4)
# Resumen box as table
t = Table([[Paragraph("<b>Resultados de los ejercicios</b>", sCellW),
            Paragraph("<b>Papantla</b>", sCellW)]], colWidths=[90*mm, 90*mm])
t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), C_GREEN_D), ("BOX", (0,0), (-1,-1), 0.6, C_LINE),
                       ("INNERGRID", (0,0), (-1,-1), 0.4, C_LINE), ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
                       ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4)]))
story.append(t)
t2 = Table([[Paragraph("Huella hídrica personal: <b>2 680 L/día</b> (978 m³/año).<br/>Huella de carbono personal: <b>3.59 t CO₂e/año</b> (promedio de México ≈3.6 t).", sCell),
             Paragraph("Solo queda <b>9 %</b> de cobertura forestal (130.5 km² de 1 458.5 km²). Agricultura 58 %, pastizales 32 %.", sCell)]],
           colWidths=[90*mm, 90*mm])
t2.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), HexColor("#E3F2E9")), ("BOX", (0,0), (-1,-1), 0.6, C_LINE),
                        ("INNERGRID", (0,0), (-1,-1), 0.4, C_LINE), ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
                        ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6), ("VALIGN", (0,0), (-1,-1), "TOP")]))
story.append(t2)

P("1 &nbsp; Huella hídrica: qué es y cómo se calcula", sH1)
P("La <b>huella hídrica</b> es el volumen total de agua dulce utilizada, de forma directa e indirecta, para producir los bienes y servicios que consumimos (Water Footprint Network, WFN). No es solo el agua que bebemos: incluye el agua de lluvia, de riego y la necesaria para diluir la contaminación en cada etapa del ciclo de vida.", sBody)
P("Tipos (WFN)", sH2)
B("<b>Verde:</b> agua de lluvia almacenada en el suelo que absorben las plantas. Es la mayor parte en los alimentos.")
B("<b>Azul:</b> agua de ríos, lagos y acuíferos que se extrae y no regresa a la misma cuenca en el mismo periodo (riego, agua potable, industria).")
B("<b>Gris:</b> agua dulce necesaria para diluir fertilizantes y residuos hasta cumplir las normas de calidad.")
P("<b>Fórmula general:</b> &nbsp; HH total = HH verde + HH azul + HH gris. &nbsp; Unidades: L/kg, L/producto, m³/persona/año. Normas: ISO 14046 y metodología WFN (objetivo → contabilidad → sostenibilidad → respuestas).", sBody)
P("Ejercicio 1 — calculado paso a paso (valores WFN)", sH2)
data = [[Paragraph("Producto / persona", sCellW), Paragraph("Verde", sCellW), Paragraph("Azul", sCellW), Paragraph("Gris", sCellW), Paragraph("Total", sCellW)],
        [Paragraph("1 kg de carne de res", sCellB), Paragraph("13 950 L (93 %)", sCell), Paragraph("600 L (4 %)", sCell), Paragraph("450 L (3 %)", sCell), Paragraph("<b>15 000 L/kg</b>", sCell)],
        [Paragraph("Persona en un día", sCellB), Paragraph("—", sCell), Paragraph("—", sCell), Paragraph("—", sCell), Paragraph("<b>2 680 L/día</b>", sCell)]]
tt = Table(data, colWidths=[52*mm, 32*mm, 28*mm, 28*mm, 40*mm], repeatRows=1)
tt.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), C_GREEN_D), ("TEXTCOLOR", (0,0), (-1,0), white),
                        ("ROWBACKGROUNDS", (0,1), (-1,-1), [white, HexColor("#EDF1EE")]),
                        ("GRID", (0,0), (-1,-1), 0.5, C_LINE), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
                        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4)]))
story.append(tt); SP(4)
P("Persona: directa en casa ≈90 L/día (beber, ducha, baño) + alimentos ≈2 500 L/día + ropa prorrateada ≈90 L/día = <b>2 680 L/día = 978 m³/año</b>, por debajo del promedio mundial (≈1 385 m³/año). Otros valores WFN: camiseta de algodón 2 700 L, taza de café 140 L, 1 L de leche ≈1 000 L, 1 kg de queso 5 060 L, 1 kg de lentejas 1 250 L. <b>Pasos en la plataforma WFN:</b> elegir “personal” y país → registrar dieta y hogar → la plataforma clasifica verde/azul/gris → sumar y comparar.", sBody)

P("2 &nbsp; Huella de carbono: qué es y cómo se calcula", sH1)
P("La <b>huella de carbono</b> es la cantidad total de gases de efecto invernadero (GEI) emitidos por una persona, producto u organización en un año, expresada en <b>toneladas de CO₂ equivalente (t CO₂e)</b>. Cada gas se convierte a CO₂e con su Potencial de Calentamiento Global (GHG Protocol; ISO 14064/14067).", sBody)
B("<b>Alcance 1 (directas):</b> combustibles que quemas tú (gasolina, diésel, gas LP).")
B("<b>Alcance 2 (energía adquirida):</b> electricidad que compras (CFE).")
B("<b>Alcance 3 (cadena de valor):</b> alimentos, compras, transporte externo, viajes y residuos.")
P("<b>Fórmula universal:</b> &nbsp; Emisiones = Dato de actividad × Factor de emisión. &nbsp; Ej.: kWh, litros, km o kg × kg CO₂e por unidad → kg CO₂e → ÷1 000 → t CO₂e. Los factores deben ser oficiales del país (en México: SEMARNAT/INECC y CFE).", sBody)
P("Ejercicio 2 — calculado con factores de México", sH2)
P("Factores usados: electricidad del Sistema Eléctrico Nacional 2024 = <b>0.444 kg CO₂e/kWh</b> (SEMARNAT); gasolina = <b>2.332 kg/L</b> e INECC; gas LP ≈3.00 kg/kg (combustión); vuelo = 0.15 kg/pasajero-km (escenario genérico).", sBody)
data = [[Paragraph("Fuente (alcance)", sCellW), Paragraph("Dato de actividad", sCellW), Paragraph("× Factor México", sCellW), Paragraph("= kg CO₂e/año", sCellW)],
        [Paragraph("Electricidad CFE (2)", sCellB), Paragraph("150 kWh/mes × 12 = 1 800 kWh", sCell), Paragraph("0.444 kg/kWh", sCell), Paragraph("799", sCell)],
        [Paragraph("Gasolina auto (1)", sCellB), Paragraph("40 km/sem × 52 = 2 080 km → 208 L", sCell), Paragraph("2.332 kg/L", sCell), Paragraph("485", sCell)],
        [Paragraph("Gas LP casa (1)", sCellB), Paragraph("10 kg/mes × 12 = 120 kg", sCell), Paragraph("3.00 kg/kg", sCell), Paragraph("360", sCell)],
        [Paragraph("Alimentación + compras (3)", sCellB), Paragraph("Estimación plataforma (dieta mixta)", sCell), Paragraph("—", sCell), Paragraph("1 800", sCell)],
        [Paragraph("Vuelo (3)", sCellB), Paragraph("1 000 km/año", sCell), Paragraph("0.15 kg/pas.-km", sCell), Paragraph("150", sCell)],
        [Paragraph("<b>Total</b>", sCellB), Paragraph("799 + 485 + 360 + 1 800 + 150 = 3 594 kg", sCell), Paragraph("", sCell), Paragraph("<b>3.59 t CO₂e/año</b>", sCell)]]
tt = Table(data, colWidths=[48*mm, 62*mm, 32*mm, 38*mm], repeatRows=1)
tt.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), C_GREEN_D), ("TEXTCOLOR", (0,0), (-1,0), white),
                        ("ROWBACKGROUNDS", (0,1), (-1,-2), [white, HexColor("#EDF1EE")]),
                        ("BACKGROUND", (0,-1), (-1,-1), HexColor("#E3F2E9")),
                        ("GRID", (0,0), (-1,-1), 0.5, C_LINE), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
                        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4)]))
story.append(tt); SP(4)
P("Comparación: <b>3.59 t</b> es igual al promedio de México (≈3.6 t/persona/año) y está por encima de la meta del Acuerdo de París (&lt;2.0 t), por lo que habría que bajar ≈44 %. <b>Pasos en la plataforma:</b> definir año y límites → recopilar recibos (kWh CFE, litros, km) → aplicar el factor oficial → sumar por alcance → pasar a toneladas. <b>Reducir:</b> menos carne, electricidad eficiente, transporte público/bici y compras responsables.", sBody)

P("3 &nbsp; Plataformas digitales consultadas", sH1)
data = [[Paragraph("Plataforma", sCellW), Paragraph("Qué calcula", sCellW), Paragraph("Dónde", sCellW)],
        [Paragraph("Water Footprint Network — calculadora personal", sCellB), Paragraph("Huella hídrica personal por dieta, hogar y país", sCell), Paragraph("waterfootprint.org", sCell)],
        [Paragraph("GRACE Communications", sCellB), Paragraph("Huella hídrica diaria", sCell), Paragraph("gracecomm.org", sCell)],
        [Paragraph("FAO — CROPWAT", sCellB), Paragraph("Huella hídrica agrícola (verde y azul)", sCell), Paragraph("fao.org", sCell)],
        [Paragraph("SEMARNAT / INECC — México", sCellB), Paragraph("Factores de huella de carbono (SEN, gasolina, RENE)", sCell), Paragraph("gob.mx/semarnat", sCell)],
        [Paragraph("MITECO — calculadora Excel", sCellB), Paragraph("Huella de carbono alcances 1+2 (referencia)", sCell), Paragraph("miteco.gob.es", sCell)],
        [Paragraph("Global Forest Watch", sCellB), Paragraph("Pérdida forestal por municipio (Papantla)", sCell), Paragraph("globalforestwatch.org", sCell)]]
tt = Table(data, colWidths=[62*mm, 72*mm, 46*mm], repeatRows=1)
tt.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), C_GREEN_D), ("TEXTCOLOR", (0,0), (-1,0), white),
                        ("ROWBACKGROUNDS", (0,1), (-1,-1), [white, HexColor("#EDF1EE")]),
                        ("GRID", (0,0), (-1,-1), 0.5, C_LINE), ("VALIGN", (0,0), (-1,-1), "TOP"),
                        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
                        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4)]))
story.append(tt)

P("4 &nbsp; Papantla: contexto y causas de la deforestación", sH1)
P("Papantla está en la costa norte de Veracruz, en la región <b>Totonacapan</b> (zona arqueológica El Tajín, vainilla). Su vegetación original era <b>selva mediana subperennifolia</b>, con selvas inundables, popales y tulares en la costa, y ríos de las cuencas de Tecolutla y Cazones. Hoy el territorio está transformado: de <b>1 458.5 km²</b>, <b>846.9 km² (58 %) son agricultura</b>, <b>463.4 km² (32 %) pastizales</b> y solo <b>130.5 km² (9 %) vegetación secundaria/bosque</b> (INEGI). Global Forest Watch reporta <b>13 000 ha de bosque natural en 2020 (9.0 %)</b> y una pérdida de <b>200 ha ≈ 95 kt de CO₂</b>. La producción que presiona el bosque incluye maíz (26 460 ha), plátano (1 830 ha) y ganadería bovina (4 698 t de carne), con 100 % de agricultura de temporal (SIAP 2013).", sBody)
P("En Veracruz, la CONAFOR / Sistema Nacional de Monitoreo Forestal registró <b>239 768 ha deforestadas entre 2001 y 2018 (13 320 ha/año)</b>: 192 240 ha pasaron a praderas, 44 563 ha a agricultura y 2 965 ha a asentamientos; el 78 % del impacto fue en selvas cálido-húmedas, el ecosistema de Papantla. Las <b>causas (raíces del diagrama)</b> son: <b>1)</b> ganadería extensiva (la principal; 50.6 % de Veracruz es ganadería), <b>2)</b> agricultura temporal con roza-tumba-quema, <b>3)</b> tala clandestina y leña, <b>4)</b> asentamientos y caminos, y <b>5)</b> falta de ordenamiento territorial y de alternativas económicas. El resultado es un paisaje fragmentado: monocultivos, potreros, acahuales y pequeños parches de selva solo en las cimas de los cerros.", sBody)

story.append(NextPageTemplate("landscape"))
story.append(PageBreak())
story.append(RLImage(TREE_PNG, width=277*mm, height=(277*1600/2400)*mm))
story.append(NextPageTemplate("portrait"))
story.append(PageBreak())

P("6 &nbsp; Conclusiones y fuentes", sH1)
B("La huella hídrica se calcula sumando verde + azul + gris; la de carbono, multiplicando dato de actividad por factor de emisión oficial. En ambos casos, la dieta y el consumo son lo que más pesa.")
B("Los ejercicios dan 2 680 L/día de agua y 3.59 t CO₂e/año de carbono, reproducibles en las plataformas citadas con datos propios (dieta, recibo CFE, litros de gasolina).")
B("En Papantla solo queda 9 % de bosque. El diagrama muestra que las raíces (ganadería, agricultura temporal, tala, asentamientos y falta de ordenamiento) causan la deforestación, que a su vez produce seis consecuencias; la copa ofrece las soluciones.")
P("Fuentes: Water Footprint Network (waterfootprint.org) e ISO 14046; GHG Protocol e ISO 14064/14067; SEMARNAT/INECC México (factor eléctrico SEN 2024, gasolina, RENE, INEGYCEI); CONAFOR / Sistema Nacional de Monitoreo Forestal (Veracruz 2001–2018); Global Forest Watch, tablero Papantla; INEGI, SIAP y Universidad Veracruzana (uso de suelo y producción de Papantla).", sSmall)

doc.build(story)
print("PDF:", OUT_PDF, os.path.getsize(OUT_PDF))
