# -*- coding: utf-8 -*-
"""PDF imprimible de la tarea (informe) + imagen del diagrama de árbol con PIL."""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image as RLImage, PageBreak, HRFlowable, KeepTogether)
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
# Version entera estilo alumno: solo palabras cortas en cada caja para que no se salgan.
W, H = 2400, 1500
img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)
GREEN = (27, 122, 77); GREEN_D = (15, 92, 56); GREEN_L = (227, 242, 233)
BROWN = (122, 74, 33); BROWN_L = (245, 232, 216); INK = (20, 43, 30); INK2 = (46, 68, 58); MUTED = (91, 107, 98)

def box(x, y, w, h, fill, outline, width=4, radius=20):
    d.rounded_rectangle([x, y, x+w, y+h], radius=radius, fill=fill, outline=outline, width=width)
def ctext(cx, y, lines, size=34, color=INK, bold=True, lh=44):
    f = F(size, bold)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text((cx - tw/2, y + i*lh), ln, fill=color, font=f)
def ltext(x, y, lines, size=30, color=INK2, bold=False, lh=40):
    f = F(size, bold)
    for i, ln in enumerate(lines):
        d.text((x, y + i*lh), ln, fill=color, font=f)

ctext(W//2, 20, ["Diagrama de árbol"], size=52, color=INK, lh=60)
ctext(W//2, 85, ["Deterioro ambiental en Papantla por la deforestación"], size=32, color=INK2, bold=False)
ctext(W//2, 130, ["Raíces = causas  •  Tronco = deforestación  •  Ramas = consecuencias  •  Copa = soluciones"], size=26, color=MUTED, bold=False)
d.text((60, 185), "COPA", fill=GREEN_D, font=F(30, True))
copa = ["Reforestación", "Vainilla con sombra", "Silvopastoriles"]
for i, t in enumerate(copa):
    x = 520 + i*460
    box(x, 180, 420, 100, GREEN_L, GREEN)
    ctext(x+210, 205, [t], size=32, color=GREEN_D)
box(900, 400, 600, 160, BROWN, BROWN)
ctext(1200, 420, ["DEFORESTACIÓN", "EN PAPANTLA"], size=40, color=(255,255,255), lh=48)
ctext(1200, 515, ["solo queda 9% de bosque"], size=28, color=(245,232,216), bold=False)
d.line([1200, 280, 1200, 400], fill=BROWN, width=8)
d.line([1200, 560, 1200, 920], fill=BROWN, width=8)
d.text((60, 300), "RAMAS - CONSECUENCIAS", fill=GREEN_D, font=F(28, True))
d.text((1750, 300), "RAMAS - CONSECUENCIAS", fill=GREEN_D, font=F(28, True))
left = ["Pérdida de biodiversidad", "Erosión del suelo", "Falta de agua"]
right = ["Más CO2 y calor", "Daño a la comunidad", "Pérdidas económicas"]
for i, t in enumerate(left):
    y = 350 + i*190
    box(60, y, 660, 140, (255,255,255), GREEN)
    ctext(390, y+45, [t], size=34, color=INK)
    d.line([720, y+70, 900, 480], fill=GREEN, width=4)
for i, t in enumerate(right):
    y = 350 + i*190
    box(1680, y, 660, 140, (255,255,255), GREEN)
    ctext(2010, y+45, [t], size=34, color=INK)
    d.line([1500, 480, 1680, y+70], fill=GREEN, width=4)
d.line([60, 920, 2340, 920], fill=BROWN, width=6)
d.text((60, 930), "SUELO", fill=BROWN, font=F(26, True))
d.text((60, 970), "RAÍCES - CAUSAS", fill=BROWN, font=F(28, True))
roots = [["Ganadería", "extensiva"], ["Agricultura", "temporal"], ["Tala ilegal"], ["Asentamientos"], ["Sin ordenamiento"]]
for i, lines in enumerate(roots):
    x = 60 + i*460
    box(x, 1030, 420, 120, BROWN_L, BROWN)
    if len(lines) == 1:
        ctext(x+210, 1070, lines, size=32, color=BROWN)
    else:
        ctext(x+210, 1045, lines, size=32, color=BROWN, lh=40)
    d.line([x+210, 920, x+210, 1030], fill=BROWN, width=4)
ltext(60, 1220, ["Cómo leerlo: las raíces (abajo) causan la deforestación (tronco), que produce las consecuencias (ramas).", "La copa (arriba) muestra las soluciones. La explicación de cada rama está en el texto."], size=28, color=MUTED)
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

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=14*mm, bottomMargin=12*mm,
                        title="Tarea 2 y 3 — Huella hídrica y de carbono + Deforestación en Papantla", author="Tarea escolar — Papantla, Veracruz")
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

story.append(PageBreak())
P("Diagrama de árbol", ParagraphStyle("TreeTitle", parent=sTitle, alignment=TA_CENTER, fontSize=24, leading=28))
P("Deterioro ambiental en Papantla por la deforestación", ParagraphStyle("TreeSub", parent=sBody, alignment=TA_CENTER, fontSize=12, leading=15, textColor=C_MUTED))
P("Raíces = causas &nbsp;•&nbsp; Tronco = deforestación &nbsp;•&nbsp; Ramas = consecuencias &nbsp;•&nbsp; Copa = soluciones", ParagraphStyle("TreeLeg", parent=sSmall, alignment=TA_CENTER))
SP(4)
story.append(RLImage(TREE_PNG, width=180*mm, height=112*mm))
SP(6)
P("Más información del diagrama", sH2)
P("<b>Raíces (causas).</b> La ganadería extensiva es la causa principal en Veracruz: ocupa 50.6 % del estado y en Papantla los pastizales ya son 463.4 km². La agricultura temporal de maíz (26 460 ha) y plátano (1 830 ha) usa roza-tumba-quema y, cuando el suelo se agota, se abre nueva selva. La tala ilegal y la leña fragmentan el bosque en parches pequeños. Los asentamientos y caminos abren el bosque y traen más presión. Sin ordenamiento territorial ni alternativas económicas, el bosque se ve como terreno libre para convertir.", sBody)
P("<b>Tronco (deforestación).</b> La vegetación original de Papantla era selva mediana subperennifolia, con selvas inundables y tulares en la costa. Hoy solo queda 9 % de cobertura forestal (130.5 km² de 1 458.5 km²; Global Forest Watch: 13 000 ha de bosque natural en 2020). La pérdida reportada es de 200 ha, equivalente a 95 kt de CO₂. En todo Veracruz se deforestaron 239 768 ha entre 2001 y 2018 (13 320 ha/año), y el 78 % fue en selvas cálido-húmedas como la de Papantla.", sBody)
P("<b>Ramas (consecuencias).</b> Al perder la selva se pierde biodiversidad: desaparecen especies que no viven en potreros y se afectan los polinizadores de la vainilla, cultivo emblemático totonaco, así como la pesca costera que depende de manglares y selvas inundables. Sin raíces que sujeten la tierra hay erosión y el suelo fértil se va con la lluvia. El bosque captaba lluvia y regulaba los ríos Tecolutla y Cazones; sin él hay menos agua en secas e inundaciones en lluvias. Al talar y quemar se libera el CO₂ guardado y sube el calor local. Las comunidades totonacas, la zona de El Tajín y la salud se ven afectadas por el calor, el humo y la falta de agua. La agricultura de temporal y la pesca se vuelven vulnerables y los desastres salen más caros que conservar.", sBody)
P("<b>Copa (soluciones).</b> Reforestar con especies nativas de selva mediana en laderas, riberas y corredores que conecten los parches que quedan. Cultivar vainilla bajo sombra y hacer agroforestería: el árbol da sombra al cultivo y el cultivo paga por cuidar el bosque. Los sistemas silvopastoriles ponen árboles dentro de los potreros para sombra, forraje y suelo vivo sin tumbar toda la selva. A esto se suman proteger ríos y manantiales, ordenar el territorio, vigilar la tala ilegal, educar en la escuela y el ejido, y el pago por servicios ambientales de la CONAFOR, que paga a las comunidades por conservar bosque, agua y carbono.", sBody)

P("6 &nbsp; Conclusiones y fuentes", sH1)
B("La huella hídrica se calcula sumando verde + azul + gris; la de carbono, multiplicando dato de actividad por factor de emisión oficial. En ambos casos, la dieta y el consumo son lo que más pesa.")
B("Los ejercicios dan 2 680 L/día de agua y 3.59 t CO₂e/año de carbono, reproducibles en las plataformas citadas con datos propios (dieta, recibo CFE, litros de gasolina).")
B("En Papantla solo queda 9 % de bosque. El diagrama muestra que las raíces (ganadería, agricultura temporal, tala, asentamientos y falta de ordenamiento) causan la deforestación, que a su vez produce seis consecuencias; la copa ofrece las soluciones.")
P("Fuentes: Water Footprint Network (waterfootprint.org) e ISO 14046; GHG Protocol e ISO 14064/14067; SEMARNAT/INECC México (factor eléctrico SEN 2024, gasolina, RENE, INEGYCEI); CONAFOR / Sistema Nacional de Monitoreo Forestal (Veracruz 2001–2018); Global Forest Watch, tablero Papantla; INEGI, SIAP y Universidad Veracruzana (uso de suelo y producción de Papantla).", sSmall)

doc.build(story)
print("PDF:", OUT_PDF, os.path.getsize(OUT_PDF))
