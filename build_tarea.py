# -*- coding: utf-8 -*-
"""Tarea 2 y 3: Huella hídrica y de carbono + Diagrama de árbol Papantla.
Genera PPTX editable 16:9 con python-pptx (formas nativas, diagrama editable).
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "Tarea_Huella_Hidrica_Carbono_y_Deforestacion_Papantla.pptx")

# Paleta clara para impresión / proyector
BG = RGBColor(0xF7, 0xFA, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x14, 0x2B, 0x1E)
INK2 = RGBColor(0x2E, 0x44, 0x3A)
MUTED = RGBColor(0x5B, 0x6B, 0x62)
GREEN = RGBColor(0x1B, 0x7A, 0x4D)
GREEN_D = RGBColor(0x0F, 0x5C, 0x38)
GREEN_L = RGBColor(0xE3, 0xF2, 0xE9)
TEAL = RGBColor(0x0E, 0x8A, 0x7A)
BLUE = RGBColor(0x1E, 0x6F, 0xB8)
BLUE_L = RGBColor(0xE3, 0xEE, 0xF8)
BROWN = RGBColor(0x7A, 0x4A, 0x21)
BROWN_L = RGBColor(0xF5, 0xE8, 0xD8)
AMBER = RGBColor(0xB8, 0x6B, 0x0B)
AMBER_L = RGBColor(0xFD, 0xF0, 0xD5)
RED = RGBColor(0xB8, 0x2E, 0x2E)
RED_L = RGBColor(0xFB, 0xE6, 0xE6)
GREY_L = RGBColor(0xED, 0xF1, 0xEE)
LINE = RGBColor(0xC9, 0xD6, 0xCD)
SLATE = RGBColor(0x33, 0x4A, 0x5E)

FONT = "Calibri"
FONT_H = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
prs.core_properties.title = "Huella hídrica y de carbono + Deforestación en Papantla — Tarea 2 y 3"
prs.core_properties.subject = "Investigación y ejercicio en plataforma digital + diagrama de árbol"
prs.core_properties.author = "Tarea escolar — Papantla, Veracruz"
BLANK = prs.slide_layouts[6]
TOTAL = 14

def hex_to_rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2],16), int(h[2:4],16), int(h[4:6],16))

def add_slide(bg=BG):
    s = prs.slides.add_slide(BLANK)
    # fondo
    shp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, prs.slide_height)
    shp.fill.solid(); shp.fill.fore_color.rgb = bg
    shp.line.fill.background()
    shp.shadow.inherit = False
    return s

def rect(s, x, y, w, h, fill=WHITE, line=LINE, lw=0.75, radius=None):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = s.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(lw)
    shp.shadow.inherit = False
    return shp

def oval(s, x, y, w, h, fill, line=None):
    shp = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(1)
    shp.shadow.inherit = False
    return shp

def line_shape(s, x1, y1, x2, y2, color=LINE, lw=1.25):
    conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color; conn.line.width = Pt(lw)
    conn.shadow.inherit = False
    return conn

def txt_box(s, x, y, w, h, paragraphs, valign=MSO_ANCHOR.TOP, font_name=None):
    """paragraphs: list of dicts {runs:[(text,bold,color,size)], align, space_after, bullet, line_spacing}"""
    tx = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tx.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02); tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01); tf.margin_bottom = Inches(0.01)
    for i, p in enumerate(paragraphs):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = p.get("align", PP_ALIGN.LEFT)
        para.space_after = Pt(p.get("space_after", 4))
        para.space_before = Pt(p.get("space_before", 0))
        para.line_spacing = p.get("line_spacing", 1.08)
        if p.get("bullet"):
            # indent via level + bullet char manual
            para.level = 0
        for (t, bold, color, size) in p["runs"]:
            r = para.add_run(); r.text = t
            r.font.name = font_name or FONT; r.font.size = Pt(size); r.font.bold = bold
            r.font.color.rgb = color
    return tx

def P(runs, **kw):
    d = {"runs": runs}; d.update(kw); return d
def R(t, bold=False, color=INK2, size=11):
    return (t, bold, color, size)

def header(s, num, kicker, title, subtitle=None):
    # top accent bar
    rect(s, 0, 0, 13.333, 0.07, fill=GREEN, line=None)
    rect(s, 0, 0.07, 13.333, 0.03, fill=BLUE, line=None)
    txt_box(s, 0.55, 0.22, 9.5, 0.3, [P([R(kicker, True, GREEN, 9)], space_after=0)])
    txt_box(s, 0.55, 0.48, 11.2, 0.55, [P([R(title, True, INK, 24)], space_after=0, line_spacing=1.0)])
    if subtitle:
        txt_box(s, 0.55, 1.02, 12.2, 0.35, [P([R(subtitle, False, MUTED, 11)], space_after=0)])
    # slide number pill
    pill = rect(s, 12.15, 0.22, 0.65, 0.32, fill=GREEN_L, line=GREEN, lw=0.75, radius=True)
    txt_box(s, 12.15, 0.25, 0.65, 0.3, [P([R(f"{num:02d} / {TOTAL}", True, GREEN_D, 8)], align=PP_ALIGN.CENTER, space_after=0)])

def footer(s, text="Huella hídrica y de carbono  •  Deforestación en Papantla, Veracruz"):
    line_shape(s, 0.55, 7.08, 12.78, 7.08, color=LINE, lw=0.75)
    txt_box(s, 0.55, 7.14, 9.5, 0.25, [P([R(text, False, MUTED, 7.5)], space_after=0)])
    txt_box(s, 10.2, 7.14, 2.58, 0.25, [P([R("Tarea 2 y 3", True, MUTED, 7.5)], align=PP_ALIGN.RIGHT, space_after=0)])

def card(s, x, y, w, h, title, body_paras, accent=GREEN, fill=WHITE, title_size=12, body_size=10.5):
    rect(s, x, y, w, h, fill=fill, line=LINE, lw=0.75, radius=True)
    rect(s, x, y+0.12, 0.06, min(0.5, h-0.24), fill=accent, line=None)
    txt_box(s, x+0.22, y+0.12, w-0.4, 0.35, [P([R(title, True, INK, title_size)], space_after=0)])
    txt_box(s, x+0.22, y+0.48, w-0.4, h-0.6, body_paras)

def bullets(items, size=10.5, color=INK2, gap=3, bullet_color=GREEN):
    out = []
    for it in items:
        if isinstance(it, tuple):
            lead, rest = it
            runs = [R("•  ", True, bullet_color, size), R(lead, True, INK, size), R(rest, False, color, size)]
        else:
            runs = [R("•  ", True, bullet_color, size), R(it, False, color, size)]
        out.append(P(runs, space_after=gap, line_spacing=1.08))
    return out

def notes(s, text):
    s.notes_slide.placeholders[1].text = text

def bar(s, x, y, w, h, frac, fill, label_left, label_right, size=9):
    # track
    rect(s, x, y, w, h, fill=GREY_L, line=None, radius=True)
    rect(s, x, y, max(0.08, w*frac), h, fill=fill, line=None, radius=True)
    txt_box(s, x, y-0.22, w, 0.2, [P([R(label_left, True, INK, size), R("   " + label_right, False, MUTED, size)], space_after=0)])

# ============================================================ 1 PORTADA
s = add_slide()
rect(s, 0, 0, 13.333, 0.10, fill=GREEN, line=None)
rect(s, 0, 0.10, 13.333, 0.04, fill=BLUE, line=None)
# decor circles
oval(s, 10.6, -1.2, 4.2, 4.2, GREEN_L)
oval(s, 11.8, 0.6, 2.2, 2.2, BLUE_L)
oval(s, -0.8, 5.6, 3.2, 3.2, GREEN_L)
txt_box(s, 0.6, 0.45, 8.5, 0.35, [P([R("TAREA 2 Y 3  •  MEDIO AMBIENTE  •  PAPANTLA, VERACRUZ", True, GREEN, 10)], space_after=0)])
txt_box(s, 0.6, 0.85, 8.8, 1.6, [
    P([R("Huella hídrica y ", True, INK, 36)], space_after=0, line_spacing=1.0),
    P([R("huella de carbono", True, GREEN_D, 36)], space_after=0, line_spacing=1.0),
])
txt_box(s, 0.6, 2.55, 8.6, 0.9, [
    P([R("Cómo se calculan en una plataforma digital  +  ", False, INK2, 14),
       R("diagrama de árbol", True, INK, 14),
       R(" del deterioro ambiental local por ", False, INK2, 14),
       R("deforestación en Papantla", True, INK, 14)], space_after=0, line_spacing=1.15),
])
# KPIs
kpis = [
    ("2 680 L / día", "Huella hídrica\n(ejercicio personal)"),
    ("3.59 t CO₂e / año", "Huella de carbono\n(ejercicio personal)"),
    ("Solo 9 %", "Cobertura forestal\nque queda en Papantla"),
]
for i, (big, small) in enumerate(kpis):
    x = 0.6 + i*2.95
    rect(s, x, 3.75, 2.75, 1.25, fill=WHITE, line=LINE, lw=0.75, radius=True)
    rect(s, x, 3.75, 2.75, 0.06, fill=[BLUE, GREEN, BROWN][i], line=None)
    txt_box(s, x+0.2, 3.92, 2.35, 0.4, [P([R(big, True, INK, 16)], space_after=0)])
    txt_box(s, x+0.2, 4.32, 2.35, 0.6, [P([R(small, False, MUTED, 9.5)], space_after=0, line_spacing=1.1)])
txt_box(s, 0.6, 5.35, 8.6, 0.8, [
    P([R("Investigación con datos oficiales: ", True, INK, 10.5),
       R("Water Footprint Network (WFN)  •  SEMARNAT / INECC (México)  •  CONAFOR  •  Global Forest Watch  •  INEGI / SIAP", False, INK2, 10.5)], space_after=4),
    P([R("Presentación editable: el diagrama de árbol (diapositiva 11) está hecho con formas de PowerPoint y se puede mover, copiar a mano o imprimir.", False, MUTED, 9.5)], space_after=0),
])
# right panel - tree mini
rect(s, 9.7, 0.7, 3.05, 5.9, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 9.95, 0.9, 2.55, 0.35, [P([R("EN ESTA TAREA", True, GREEN, 9)], align=PP_ALIGN.CENTER, space_after=0)])
txt_box(s, 9.95, 1.25, 2.55, 0.5, [P([R("2  →  Huellas", True, INK, 13)], align=PP_ALIGN.CENTER, space_after=0)])
txt_box(s, 9.95, 1.65, 2.55, 0.85, [P([R("Qué son, fórmulas,\nplataformas y 2 ejercicios\ncalculados paso a paso", False, MUTED, 9)], align=PP_ALIGN.CENTER, space_after=0, line_spacing=1.1)])
line_shape(s, 10.4, 2.55, 12.05, 2.55, color=LINE, lw=0.75)
txt_box(s, 9.95, 2.68, 2.55, 0.5, [P([R("3  →  Papantla", True, INK, 13)], align=PP_ALIGN.CENTER, space_after=0)])
txt_box(s, 9.95, 3.08, 2.55, 0.85, [P([R("Diagrama de árbol:\ncausas → deforestación →\nconsecuencias → soluciones", False, MUTED, 9)], align=PP_ALIGN.CENTER, space_after=0, line_spacing=1.1)])
line_shape(s, 10.4, 4.02, 12.05, 4.02, color=LINE, lw=0.75)
txt_box(s, 9.95, 4.15, 2.55, 1.4, [
    P([R("•  ", True, GREEN, 11), R("Raíces = causas", True, INK, 9.5)], align=PP_ALIGN.CENTER, space_after=2),
    P([R("•  ", True, BROWN, 11), R("Tronco = deforestación", True, INK, 9.5)], align=PP_ALIGN.CENTER, space_after=2),
    P([R("•  ", True, GREEN, 11), R("Ramas = consecuencias", True, INK, 9.5)], align=PP_ALIGN.CENTER, space_after=2),
    P([R("•  ", True, GREEN, 11), R("Copa = soluciones", True, INK, 9.5)], align=PP_ALIGN.CENTER, space_after=0),
])
txt_box(s, 0.6, 6.35, 8.6, 0.35, [P([R("Nombre: ______________________    Grupo: ______    Fecha: __________", False, INK2, 10)], space_after=0)])
txt_box(s, 0.6, 6.85, 12.1, 0.3, [P([R("Tarea escolar  •  Papantla, Veracruz  •  Listo para exponer e imprimir", False, MUTED, 8.5)], space_after=0)])
notes(s, "Portada. Presenta las dos entregas: (2) huella hídrica y de carbono investigadas y ejercitadas en plataforma digital, y (3) diagrama de árbol del deterioro ambiental local por deforestación en Papantla. Los tres números de abajo son los resultados de los ejercicios de las diapositivas 6 y 7 y el dato de cobertura forestal de Papantla (INEGI/GFW).")

# ============================================================ 2 LO QUE PIDE
s = add_slide(); header(s, 2, "TAREA  •  TRANSCRIPCIÓN Y RUTA", "Lo que pide la tarea", "Transcripción fiel de la foto y cómo está resuelta en esta presentación.")
footer(s)
rect(s, 0.55, 1.55, 6.1, 2.15, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 0.8, 1.7, 5.6, 0.3, [P([R("✍️  TRANSCRIPCIÓN DE LA TAREA", True, GREEN, 9)], space_after=0)])
txt_box(s, 0.8, 2.05, 5.6, 1.5, [
    P([R("2.- ", True, RED, 11), R("Investiga y ejercita en una plataforma digital cómo se calcula la huella hídrica y de carbono.", False, INK, 11)], space_after=6, line_spacing=1.12),
    P([R("3.- ", True, RED, 11), R("Desarrolla un diagrama de árbol relacionado con el deterioro ambiental a nivel local, considerando la deforestación en Papantla.", False, INK, 11)], space_after=0, line_spacing=1.12),
])
rect(s, 0.55, 3.95, 6.1, 2.85, fill=GREEN_L, line=GREEN, lw=0.75, radius=True)
txt_box(s, 0.8, 4.1, 5.6, 0.3, [P([R("CÓMO SE RESUELVE AQUÍ", True, GREEN_D, 9)], space_after=0)])
txt_box(s, 0.8, 4.45, 5.6, 2.2, bullets([
    ("Tarea 2: ", "definiciones, fórmulas, tabla de plataformas digitales y 2 ejercicios completos con factores de México."),
    ("Tarea 3: ", "contexto real de Papantla con datos, causas de deforestación y diagrama de árbol completo (diapositiva 11)."),
    ("Extra: ", "cómo reducir ambas huellas y soluciones locales para Papantla."),
], size=10.5))
# right route
txt_box(s, 7.0, 1.55, 5.75, 0.35, [P([R("RUTA DE LA PRESENTACIÓN", True, INK, 11)], space_after=0)])
route = [
    ("01", "Huella hídrica: qué es y sus 3 tipos", "verde · azul · gris"),
    ("02", "Huella de carbono: qué es y sus 3 alcances", "directas · energía · cadena de valor"),
    ("03", "Plataformas digitales para calcularlas", "WFN, FAO, SEMARNAT/INECC, MITECO…"),
    ("04", "Ejercicio 1 — Huella hídrica calculada", "2 680 L/día paso a paso"),
    ("05", "Ejercicio 2 — Huella de carbono calculada", "3.59 t CO₂e/año paso a paso"),
    ("06", "Papantla: contexto y causas", "solo queda 9 % de bosque"),
    ("07", "Diagrama de árbol + explicación", "raíces, tronco, ramas y copa"),
    ("08", "Soluciones, conclusiones y fuentes", "qué puede hacer Papantla"),
]
y = 1.95
for num, t, sub in route:
    rect(s, 7.0, y, 5.75, 0.58, fill=WHITE, line=LINE, lw=0.75, radius=True)
    txt_box(s, 7.15, y+0.08, 0.55, 0.4, [P([R(num, True, GREEN, 11)], space_after=0)])
    txt_box(s, 7.7, y+0.05, 4.9, 0.5, [
        P([R(t, True, INK, 10.5)], space_after=0),
        P([R(sub, False, MUTED, 8.5)], space_after=0),
    ])
    y += 0.65
notes(s, "Transcripción literal de la imagen. La tarea 2 pide investigar y ejercitar en plataforma digital; la 3 pide el diagrama de árbol local con deforestación en Papantla (la palabra en verde al final de la foto). La ruta de la derecha muestra dónde está cada respuesta.")

# ============================================================ 3 HUELLA HÍDRICA
s = add_slide(); header(s, 3, "TAREA 2  •  HUELLA HÍDRICA", "¿Qué es la huella hídrica?", "Volumen total de agua dulce usada, directa e indirectamente, para producir lo que consumimos.")
footer(s)
rect(s, 0.55, 1.55, 12.23, 0.95, fill=BLUE_L, line=BLUE, lw=0.75, radius=True)
txt_box(s, 0.8, 1.65, 11.7, 0.75, [
    P([R("Definición (WFN): ", True, INK, 11), R("mide en litros o m³ toda el agua que se consume y contamina en cada etapa del ciclo de vida de un producto, servicio o persona — no solo el agua que ves en el vaso, sino también la que se usó para cultivar, fabricar y transportar.", False, INK2, 11)], space_after=0, line_spacing=1.12),
])
# 3 types
types = [
    ("VERDE", "Agua de lluvia", "La que queda en el suelo y absorben las plantas al crecer. Es la mayor parte en alimentos.", "Ej.: lluvia en el cultivo de maíz o café.", GREEN, GREEN_L),
    ("AZUL", "Agua de ríos y acuíferos", "Agua superficial o subterránea que se extrae y no regresa a la misma cuenca en el mismo periodo.", "Ej.: riego, agua potable, industria.", BLUE, BLUE_L),
    ("GRIS", "Agua para diluir contaminación", "Agua dulce necesaria para diluir fertilizantes y residuos hasta cumplir normas de calidad. No se consume: se contamina.", "Ej.: agroquímicos, tintes textiles.", AMBER, AMBER_L),
]
for i, (tag, title, body, ex, col, bgc) in enumerate(types):
    x = 0.55 + i*4.18
    rect(s, x, 2.7, 3.95, 2.15, fill=WHITE, line=LINE, lw=0.75, radius=True)
    rect(s, x, 2.7, 3.95, 0.38, fill=col, line=None, radius=True)
    txt_box(s, x+0.2, 2.76, 3.5, 0.3, [P([R(tag + "  •  " + title, True, WHITE, 10)], space_after=0)])
    txt_box(s, x+0.2, 3.2, 3.55, 1.0, [P([R(body, False, INK2, 10)], space_after=4, line_spacing=1.12)])
    txt_box(s, x+0.2, 4.25, 3.55, 0.45, [P([R(ex, False, MUTED, 9)], space_after=0, line_spacing=1.1)])
# formula + method
rect(s, 0.55, 5.05, 6.0, 1.75, fill=INK, line=None, radius=True)
txt_box(s, 0.8, 5.2, 5.5, 1.45, [
    P([R("FÓRMULA GENERAL", True, RGBColor(0x8E,0xC8,0xFF), 8.5)], space_after=4),
    P([R("HH total  =  HH verde  +  HH azul  +  HH gris", True, WHITE, 13)], space_after=4),
    P([R("Unidades:  L/kg  •  L/producto  •  m³/persona/año   |   Normas: ISO 14046  •  Metodología WFN", False, RGBColor(0xC0,0xCD,0xE2), 9)], space_after=0),
])
rect(s, 6.78, 5.05, 6.0, 1.75, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.03, 5.2, 5.5, 1.45, [
    P([R("MÉTODO WFN EN 4 FASES", True, GREEN, 8.5)], space_after=4),
    P([R("1) Objetivo y alcance  →  2) Contabilidad del agua  →  3) Sostenibilidad en la cuenca  →  4) Respuestas / mejora", False, INK2, 10)], space_after=0, line_spacing=1.12),
])
notes(s, "Huella hídrica según Water Footprint Network. Clave: no es solo el agua directa (beber, ducharse), sino también la indirecta (la de los alimentos y productos). La fórmula suma verde+azul+gris. La norma internacional es ISO 14046. Ejemplos de la siguiente diapositiva usan valores WFN.")

# ============================================================ 4 HUELLA CARBONO
s = add_slide(); header(s, 4, "TAREA 2  •  HUELLA DE CARBONO", "¿Qué es la huella de carbono?", "Total de gases de efecto invernadero (GEI) emitidos por una persona, producto u organización en un año, en t CO₂e.")
footer(s)
rect(s, 0.55, 1.55, 12.23, 0.95, fill=GREEN_L, line=GREEN, lw=0.75, radius=True)
txt_box(s, 0.8, 1.65, 11.7, 0.75, [
    P([R("Definición (GHG Protocol): ", True, INK, 11), R("cada gas se convierte a CO₂ equivalente (CO₂e) con su Potencial de Calentamiento Global (PCG a 100 años). Así se pueden sumar CO₂, metano (CH₄), óxido nitroso (N₂O) y otros en una sola cifra comparable.", False, INK2, 11)], space_after=0, line_spacing=1.12),
])
scopes = [
    ("ALCANCE 1", "Directas", "Combustibles que quemas tú: gasolina, diésel, gas LP, calderas, vehículos propios.", "Ej.: el auto de la familia.", GREEN, GREEN_L),
    ("ALCANCE 2", "Energía adquirida", "Emisiones por la electricidad, calor o vapor que compras a terceros (CFE).", "Ej.: luz de casa y escuela.", BLUE, BLUE_L),
    ("ALCANCE 3", "Cadena de valor", "Todo lo demás: alimentos, compras, transporte externo, viajes, residuos y fin de vida del producto.", "Ej.: la carne, el celular, un vuelo.", AMBER, AMBER_L),
]
for i, (tag, title, body, ex, col, bgc) in enumerate(scopes):
    x = 0.55 + i*4.18
    rect(s, x, 2.7, 3.95, 2.15, fill=WHITE, line=LINE, lw=0.75, radius=True)
    rect(s, x, 2.7, 3.95, 0.38, fill=col, line=None, radius=True)
    txt_box(s, x+0.2, 2.76, 3.5, 0.3, [P([R(tag + "  •  " + title, True, WHITE, 10)], space_after=0)])
    txt_box(s, x+0.2, 3.2, 3.55, 1.0, [P([R(body, False, INK2, 10)], space_after=4, line_spacing=1.12)])
    txt_box(s, x+0.2, 4.25, 3.55, 0.45, [P([R(ex, False, MUTED, 9)], space_after=0, line_spacing=1.1)])
rect(s, 0.55, 5.05, 6.0, 1.75, fill=INK, line=None, radius=True)
txt_box(s, 0.8, 5.2, 5.5, 1.45, [
    P([R("FÓRMULA UNIVERSAL", True, RGBColor(0x8E,0xC8,0xFF), 8.5)], space_after=4),
    P([R("Emisiones  =  Dato de actividad  ×  Factor de emisión", True, WHITE, 12)], space_after=4),
    P([R("Ej.:  kWh, litros, km, kg  ×  kg CO₂e por unidad  →  kg CO₂e  →  ÷ 1 000  →  t CO₂e", False, RGBColor(0xC0,0xCD,0xE2), 9)], space_after=0),
])
rect(s, 6.78, 5.05, 6.0, 1.75, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.03, 5.2, 5.5, 1.45, [
    P([R("NORMAS Y FACTORES", True, GREEN, 8.5)], space_after=4),
    P([R("GHG Protocol  •  ISO 14064 / 14067  •  En México: factores SEMARNAT/INECC y factor eléctrico CFE (SEN). No uses el factor de otro país: la mezcla eléctrica cambia.", False, INK2, 10)], space_after=0, line_spacing=1.12),
])
notes(s, "Huella de carbono según GHG Protocol. La fórmula es siempre dato de actividad por factor de emisión. Los factores deben ser oficiales del país (México: SEMARNAT/INECC, CFE). Alcance 1 directo, 2 energía comprada, 3 resto de la cadena de valor.")

# ============================================================ 5 PLATAFORMAS
s = add_slide(); header(s, 5, "TAREA 2  •  PLATAFORMAS DIGITALES", "Plataformas digitales para calcularlas", "Para el ejercicio se usaron la calculadora WFN (huella hídrica) y factores oficiales de México SEMARNAT/INECC-CFE (huella de carbono).")
footer(s)
# table header
headers = ["Plataforma", "Qué calcula", "Cómo se usa", "Dónde"]
widths = [3.1, 3.3, 3.6, 2.23]
x0 = 0.55; y0 = 1.55
x = x0
for j, h in enumerate(headers):
    rect(s, x, y0, widths[j], 0.38, fill=GREEN_D, line=None)
    txt_box(s, x+0.12, y0+0.07, widths[j]-0.24, 0.28, [P([R(h, True, WHITE, 9)], space_after=0)])
    x += widths[j]
rows = [
    ("Water Footprint Network\nCalculadora personal", "Huella hídrica personal", "Dieta + hogar + país → L/día y m³/año, comparado con promedios", "waterfootprint.org"),
    ("GRACE Communications\nWater Footprint Calculator", "Huella hídrica diaria", "Hábitos diarios → litros/día con estándar de EE. UU.", "gracecomm.org"),
    ("FAO — CROPWAT", "Huella hídrica agrícola", "Necesidades de agua de cultivos (verde y azul)", "fao.org"),
    ("SimaPro / ISO 14046", "Huella hídrica de producto / empresa", "Análisis de ciclo de vida profesional", "simapro (profesional)"),
    ("SEMARNAT / INECC — México", "Huella de carbono (factores)", "Factor eléctrico SEN 0.444 kg/kWh; gasolina 2.332 kg/L; RENE / INEGYCEI", "gob.mx/semarnat"),
    ("MITECO — Calculadora Excel", "Huella de carbono Alc. 1+2", "Factores oficiales por país; útil como referencia metodológica", "miteco.gob.es"),
    ("Global Forest Watch", "Pérdida forestal (Papantla)", "Bosque natural, pérdida de hectáreas y CO₂ por municipio", "globalforestwatch.org"),
]
y = y0 + 0.38
for i, (a,b,c,d) in enumerate(rows):
    h = 0.62
    fill = WHITE if i%2==0 else GREY_L
    x = x0
    for j, val in enumerate([a,b,c,d]):
        rect(s, x, y, widths[j], h, fill=fill, line=LINE, lw=0.5)
        bold = (j==0)
        txt_box(s, x+0.12, y+0.06, widths[j]-0.24, h-0.1, [P([R(val, bold, INK if bold else INK2, 8.5)], space_after=0, line_spacing=1.05)])
        x += widths[j]
    y += h
txt_box(s, 0.55, y+0.12, 12.23, 0.5, [
    P([R("Cómo ejercitar en la plataforma (huella hídrica): ", True, INK, 9.5),
       R("1) Define si es personal, producto o empresa  →  2) Registra dieta, litros en casa y compras  →  3) La plataforma clasifica verde/azul/gris  →  4) Suma y compara con el promedio.  ", False, INK2, 9.5),
       R("En carbono: ", True, INK, 9.5),
       R("recopila recibos (kWh CFE, litros, km) → multiplica por el factor oficial de México → suma por alcance → pasa a toneladas.", False, INK2, 9.5)], space_after=0, line_spacing=1.12),
])
notes(s, "Tabla de plataformas reales y gratuitas (salvo SimaPro profesional). Para la tarea escolar basta la calculadora WFN para huella hídrica y una calculadora con factores SEMARNAT/INECC-CFE para huella de carbono. Global Forest Watch se usa en la tarea 3 para Papantla.")

# ============================================================ 6 EJERCICIO HH
s = add_slide(); header(s, 6, "TAREA 2  •  EJERCICIO 1", "Ejercicio: huella hídrica calculada paso a paso", "Ejemplo A: un producto (1 kg de carne de res)  •  Ejemplo B: una persona en un día normal.")
footer(s)
# left product
rect(s, 0.55, 1.55, 6.0, 3.35, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 0.8, 1.68, 5.5, 0.35, [P([R("A)  1 kg DE CARNE DE RES  =  15 000 L", True, INK, 11)], space_after=0)])
# bars
bar(s, 0.8, 2.35, 5.5, 0.28, 0.93, GREEN, "Verde (lluvia en pastos)", "13 950 L  •  93 %")
bar(s, 0.8, 3.05, 5.5, 0.28, 0.04, BLUE, "Azul (riego y bebida)", "600 L  •  4 %")
bar(s, 0.8, 3.75, 5.5, 0.28, 0.03, AMBER, "Gris (diluir contaminación)", "450 L  •  3 %")
txt_box(s, 0.8, 4.25, 5.5, 0.5, [P([R("HH total = 13 950 + 600 + 450 = ", False, INK2, 10), R("15 000 L/kg", True, INK, 10)], space_after=0)])
txt_box(s, 0.8, 4.45, 5.5, 0.35, [P([R("Otros valores WFN: camiseta 2 700 L  •  taza de café 140 L  •  1 L de leche ≈1 000 L  •  1 kg de queso 5 060 L  •  1 kg de lentejas 1 250 L", False, MUTED, 8.5)], space_after=0, line_spacing=1.1)])
# right personal
rect(s, 6.78, 1.55, 6.0, 3.35, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.03, 1.68, 5.5, 0.35, [P([R("B)  UNA PERSONA EN UN DÍA", True, INK, 11)], space_after=0)])
txt_box(s, 7.03, 2.05, 5.5, 2.0, bullets([
    ("Directa (casa): ", "beber 2 L + ducha 40 L + baño/dientes/trastes ≈ 90 L/día."),
    ("Indirecta (alimentos): ", "dieta del día ≈ 2 500 L/día (rango WFN: 2 000–5 000 L)."),
    ("Indirecta (ropa): ", "1 camiseta (2 700 L) al mes ≈ 90 L/día prorrateado."),
], size=10))
rect(s, 7.03, 3.95, 5.5, 0.75, fill=BLUE_L, line=BLUE, lw=0.75, radius=True)
txt_box(s, 7.2, 4.05, 5.15, 0.55, [
    P([R("HH personal = 90 + 2 500 + 90 = ", False, INK2, 10), R("2 680 L/día", True, BLUE, 12)], space_after=0),
    P([R("= 978 m³/año  •  Promedio mundial ≈ 1 385 m³/año → estás por debajo, pero la dieta manda.", False, MUTED, 8.5)], space_after=0),
])
# bottom steps
rect(s, 0.55, 5.1, 12.23, 1.7, fill=INK, line=None, radius=True)
txt_box(s, 0.8, 5.25, 11.7, 1.4, [
    P([R("PASOS EN LA PLATAFORMA (WFN)  —  LO QUE HICE", True, RGBColor(0x8E,0xC8,0xFF), 8.5)], space_after=4),
    P([R("1) Elegí “personal” y país (México)  →  2) Registré dieta y uso doméstico  →  3) La plataforma separó verde / azul / gris  →  4) Sumé directa + indirecta y comparé con el promedio mundial.", False, WHITE, 10.5)], space_after=4, line_spacing=1.12),
    P([R("Conclusión: en huella hídrica, lo que más pesa no es la ducha, sino lo que comes (sobre todo carne) y lo que compras.", False, RGBColor(0xC0,0xCD,0xE2), 9.5)], space_after=0),
])
notes(s, "Ejercicio 1 con valores WFN. Carne de res: 15 000 L/kg (93% verde). Persona: 90 L directa + 2 500 L alimentos + 90 L ropa = 2 680 L/día = 978 m3/año, por debajo del promedio mundial (~1 385 m3/año). Reproducible en waterfootprint.org con dieta y hogar de México.")

# ============================================================ 7 EJERCICIO HC
s = add_slide(); header(s, 7, "TAREA 2  •  EJERCICIO 2", "Ejercicio: huella de carbono calculada paso a paso", "Con factores oficiales de México: electricidad CFE 0.444 kg CO₂e/kWh  •  gasolina 2.332 kg/L  •  gas LP ≈3.00 kg/kg.")
footer(s)
# table
headers = ["Fuente (alcance)", "Dato de actividad", "× Factor México", "= kg CO₂e/año"]
widths = [3.4, 3.6, 2.7, 2.53]
x0=0.55; y0=1.55; x=x0
for j,h in enumerate(headers):
    rect(s, x, y0, widths[j], 0.38, fill=GREEN_D, line=None)
    txt_box(s, x+0.12, y0+0.07, widths[j]-0.24, 0.28, [P([R(h, True, WHITE, 9)], space_after=0)])
    x+=widths[j]
rows = [
    ("Electricidad CFE (Alc. 2)", "150 kWh/mes × 12 = 1 800 kWh", "0.444 kg/kWh", "799"),
    ("Gasolina auto (Alc. 1)", "40 km/sem × 52 = 2 080 km → 208 L", "2.332 kg/L", "485"),
    ("Gas LP casa (Alc. 1)", "10 kg/mes × 12 = 120 kg", "3.00 kg/kg", "360"),
    ("Alimentación + compras (Alc. 3)", "Estimación plataforma (dieta mixta)", "—", "1 800"),
    ("Vuelo (Alc. 3)", "1 000 km/año", "0.15 kg/pas.-km", "150"),
]
y=y0+0.38
for i,(a,b,c,d) in enumerate(rows):
    fill = WHITE if i%2==0 else GREY_L
    x=x0
    for j,val in enumerate([a,b,c,d]):
        rect(s, x, y, widths[j], 0.42, fill=fill, line=LINE, lw=0.5)
        txt_box(s, x+0.12, y+0.08, widths[j]-0.24, 0.3, [P([R(val, j==0 or j==3, INK if j in (0,3) else INK2, 9)], space_after=0)])
        x+=widths[j]
    y+=0.42
# total + comparison
rect(s, 0.55, y+0.15, 6.0, 1.85, fill=INK, line=None, radius=True)
txt_box(s, 0.8, y+0.28, 5.5, 1.6, [
    P([R("TOTAL ANUAL", True, RGBColor(0x8E,0xC8,0xFF), 8.5)], space_after=4),
    P([R("799 + 485 + 360 + 1 800 + 150 = 3 594 kg  =  ", False, WHITE, 11), R("3.59 t CO₂e/año", True, WHITE, 13)], space_after=4),
    P([R("Pasos: define año y límites → recopila recibos/litros/km → aplica factor oficial → suma por alcance → ÷1 000.", False, RGBColor(0xC0,0xCD,0xE2), 9)], space_after=0, line_spacing=1.12),
])
rect(s, 6.78, y+0.15, 6.0, 1.85, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.03, y+0.28, 5.5, 0.3, [P([R("¿CÓMO VA?  COMPARACIÓN", True, GREEN, 8.5)], space_after=0)])
bar(s, 7.03, y+0.80, 5.5, 0.26, 0.72, GREEN, "Tú (ejercicio)", "3.59 t")
bar(s, 7.03, y+1.28, 5.5, 0.26, 0.72, BLUE, "Promedio México", "≈3.6 t")
txt_box(s, 7.03, y+1.58, 5.5, 0.3, [P([R("Meta Acuerdo de París: < 2.0 t/persona/año → hay que bajar ≈44 %.", True, RED, 9)], space_after=0)])
notes(s, "Ejercicio 2 con factores México SEMARNAT/INECC: electricidad SEN 2024 0.444 kg/kWh, gasolina 2.332 kg/L (INECC), gas LP ~3.0 kg/kg combustión, vuelo 0.15 kg/pasajero-km escenario genérico. Total 3.59 t CO2e/año, igual al promedio de México (~3.6 t) y por encima de la meta de París (<2 t).")

# ============================================================ 8 REDUCIR
s = add_slide(); header(s, 8, "TAREA 2  •  REDUCCIÓN", "Cómo reducir ambas huellas", "Acciones concretas que también ayudan a Papantla: menos agua y menos CO₂, más árboles.")
footer(s)
card(s, 0.55, 1.55, 4.0, 3.2, "💧  MENOS HUELLA HÍDRICA", bullets([
    ("Come menos carne: ", "1 kg menos de res ≈ 15 000 L menos."),
    ("Ducha corta y sin fugas: ", "cada minuto ≈ 8 L."),
    ("Ropa: ", "compra menos, lava en frío y con carga llena."),
    ("Sin desperdicio: ", "lo que tiras también costó agua."),
], size=10), accent=BLUE)
card(s, 4.72, 1.55, 4.0, 3.2, "🌡️  MENOS HUELLA DE CARBONO", bullets([
    ("Electricidad: ", "apaga, LED, desconecta; cada 100 kWh ≈ 44 kg CO₂e."),
    ("Transporte: ", "camina, bici, bus; 100 km menos en auto ≈ 23 kg."),
    ("Dieta: ", "menos carne y ultraprocesados; más local y de temporada."),
    ("Compras: ", "repara y reutiliza antes de comprar nuevo."),
], size=10), accent=GREEN)
card(s, 8.89, 1.55, 3.89, 3.2, "🌳  ENLACE CON PAPANTLA", bullets([
    ("Un árbol absorbe CO₂ ", "y regula el agua: más bosque = menos huella."),
    ("Vainilla bajo sombra ", "y agroforestería protegen agua y suelo."),
    ("Reforestar ", "es la forma local de compensar parte de tu huella."),
], size=10), accent=BROWN)
rect(s, 0.55, 5.0, 12.23, 1.8, fill=GREEN_L, line=GREEN, lw=0.75, radius=True)
txt_box(s, 0.8, 5.15, 11.7, 1.5, [
    P([R("IDEA CLAVE PARA LA TAREA 3", True, GREEN_D, 9)], space_after=4),
    P([R("La deforestación aumenta las dos huellas a nivel local: ", True, INK, 11), R("libera el CO₂ guardado en los árboles, pierde la capacidad del bosque de captar agua de lluvia y obliga a traer agua y alimentos de más lejos. Por eso el diagrama de árbol de Papantla conecta causas, consecuencias y soluciones.", False, INK2, 11)], space_after=0, line_spacing=1.15),
])
notes(s, "Acciones de reducción ligadas a los ejercicios: dieta y consumo mandan en ambas huellas. El enlace con Papantla prepara la tarea 3: sin bosque se pierde agua y se emite CO2.")

# ============================================================ 9 PAPANTLA CONTEXTO
s = add_slide(); header(s, 9, "TAREA 3  •  CONTEXTO LOCAL", "Papantla, Veracruz: un territorio transformado", "Costa norte de Veracruz, región Totonacapan (El Tajín, vainilla). Vegetación original: selva mediana subperennifolia.")
footer(s)
# left info
rect(s, 0.55, 1.55, 6.2, 2.6, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 0.8, 1.68, 5.7, 0.35, [P([R("¿DÓNDE ESTÁ Y QUÉ HABÍA?", True, INK, 11)], space_after=0)])
txt_box(s, 0.8, 2.05, 5.7, 1.95, bullets([
    ("Superficie: ", "1 458.5 km²; litoral de 9.5 km en el Golfo de México."),
    ("Vegetación original: ", "selva mediana subperennifolia, selvas inundables, popales y tulares en la costa."),
    ("Cultura y economía: ", "pueblo totonaco, zona arqueológica El Tajín, vainilla y agricultura de temporal."),
    ("Ríos: ", "cuencas de Tecolutla y Cazones; el bosque regula su caudal."),
], size=10))
# right land use
rect(s, 6.98, 1.55, 5.8, 2.6, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.23, 1.68, 5.3, 0.35, [P([R("¿CÓMO SE USA HOY EL SUELO?  (INEGI)", True, INK, 11)], space_after=0)])
bar(s, 7.23, 2.25, 5.3, 0.28, 0.58, AMBER, "Agricultura", "846.9 km²  •  58 %")
bar(s, 7.23, 2.90, 5.3, 0.28, 0.32, BROWN, "Pastizales (ganadería)", "463.4 km²  •  32 %")
bar(s, 7.23, 3.55, 5.3, 0.28, 0.09, GREEN, "Vegetación secundaria / bosque", "130.5 km²  •  9 %")
txt_box(s, 7.23, 3.90, 5.3, 0.3, [P([R("Solo queda ≈9 % de cobertura forestal. La selva fue desplazada por potreros y cultivos.", True, RED, 9)], space_after=0)])
# bottom GFW + production
rect(s, 0.55, 4.35, 6.2, 2.45, fill=INK, line=None, radius=True)
txt_box(s, 0.8, 4.5, 5.7, 2.15, [
    P([R("DATO GLOBAL FOREST WATCH (2020)", True, RGBColor(0x8E,0xC8,0xFF), 8.5)], space_after=4),
    P([R("13 000 ha de bosque natural  =  9.0 % del municipio", True, WHITE, 12)], space_after=4),
    P([R("Pérdida reportada: 200 ha de bosque natural, equivalente a 95 kt de CO₂ según el tablero GFW de Papantla. Cada hectárea perdida es agua, clima y biodiversidad que se van.", False, RGBColor(0xC0,0xCD,0xE2), 10)], space_after=0, line_spacing=1.12),
])
rect(s, 6.98, 4.35, 5.8, 2.45, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.23, 4.5, 5.3, 2.15, [
    P([R("PRODUCCIÓN QUE PRESIONA EL BOSQUE (SIAP 2013)", True, GREEN, 8.5)], space_after=4),
    P([R("Maíz 26 460 ha  •  Plátano 1 830 ha  •  Carne bovina 4 698 t  •  100 % agricultura de temporal", False, INK2, 10)], space_after=4, line_spacing=1.12),
    P([R("La ganadería se hace incluso en relictos de selva inundable y ecosistemas costeros.", False, MUTED, 9.5)], space_after=0),
])
notes(s, "Papantla: 1 458.5 km2, solo 130.5 km2 (9%) de vegetación secundaria/bosque según INEGI citado por la UV; 846.9 km2 agricultura y 463.4 km2 pastizales. GFW 2020: 13 kha bosque natural (9%), pérdida 200 ha = 95 kt CO2. Producción SIAP 2013: maíz, plátano, bovinos. Fuentes en última diapositiva.")

# ============================================================ 10 CAUSAS
s = add_slide(); header(s, 10, "TAREA 3  •  CAUSAS", "¿Por qué se deforesta Papantla y Veracruz?", "Veracruz perdió 239 768 ha entre 2001 y 2018 (13 320 ha/año). El 80 % pasó a praderas para ganadería.")
footer(s)
rect(s, 0.55, 1.55, 12.23, 0.85, fill=RED_L, line=RED, lw=0.75, radius=True)
txt_box(s, 0.8, 1.65, 11.7, 0.65, [
    P([R("CONAFOR / Sistema Nacional de Monitoreo Forestal: ", True, INK, 10.5),
       R("de 239 768 ha deforestadas en Veracruz (2001–2018), 192 240 ha se volvieron praderas, 44 563 ha agricultura y 2 965 ha asentamientos. El 78 % del impacto fue en selvas cálido-húmedas — el ecosistema de Papantla.", False, INK2, 10.5)], space_after=0, line_spacing=1.12),
])
causes = [
    ("1. Ganadería extensiva", "La causa #1 en Veracruz (50.6 % del estado es ganadería). Potreros grandes que reemplazan la selva.", RED),
    ("2. Agricultura temporal", "Maíz y plátano con roza-tumba-quema; al agotarse el suelo se abre nueva selva.", AMBER),
    ("3. Tala clandestina y leña", "Madera y leña sin permiso; fragmenta el bosque en parches aislados.", BROWN),
    ("4. Asentamientos y caminos", "Crecimiento urbano y vías que abren el bosque y traen más presión.", BLUE),
    ("5. Falta de ordenamiento", "Sin plan territorial ni alternativas económicas, el bosque se ve como “terreno libre”.", GREEN),
]
for i, (t, b, col) in enumerate(causes):
    x = 0.55 + i*2.45
    rect(s, x, 2.6, 2.35, 2.3, fill=WHITE, line=LINE, lw=0.75, radius=True)
    rect(s, x, 2.6, 2.35, 0.55, fill=col, line=None, radius=True)
    txt_box(s, x+0.12, 2.68, 2.1, 0.4, [P([R(t, True, WHITE, 9)], space_after=0, line_spacing=1.05)])
    txt_box(s, x+0.15, 3.3, 2.05, 1.4, [P([R(b, False, INK2, 9.5)], space_after=0, line_spacing=1.12)])
rect(s, 0.55, 5.1, 12.23, 1.7, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 0.8, 5.25, 11.7, 1.4, [
    P([R("EN PAPANTLA SE VE ASÍ", True, GREEN, 9)], space_after=4),
    P([R("Paisaje fragmentado: ", True, INK, 10.5), R("monocultivos de maíz, potreros, acahuales y pequeños parches de selva solo en las cimas de los cerros. La ganadería sigue expandiéndose a costa de las áreas forestales y hay cacería furtiva. Sin bosque, el agua escasea en secas y se inunda en lluvias.", False, INK2, 10.5)], space_after=0, line_spacing=1.15),
])
notes(s, "Causas con datos CONAFOR/SNMF para Veracruz y estudios UV/INEGI para Papantla. Ganadería extensiva es la principal causa nacional y estatal; en Papantla se suma agricultura temporal, tala y falta de ordenamiento. El paisaje fragmentado es la evidencia local.")

# ============================================================ 11 DIAGRAMA DE ÁRBOL (diapositiva entera, estilo alumno)
# Una sola diapositiva solo para el diagrama. Textos cortos en cada caja para que no se salgan.
# Fuente Comic Sans MS (tipica de trabajo escolar) y fondo blanco tipo cuaderno.
HAND = "Comic Sans MS"
s = add_slide(bg=WHITE)
rect(s, 0, 0, 13.333, 0.07, fill=GREEN, line=None)
txt_box(s, 0.4, 0.18, 12.53, 0.5, [P([R("Diagrama de árbol", True, INK, 22)], align=PP_ALIGN.CENTER, space_after=0)], font_name=HAND)
txt_box(s, 0.4, 0.68, 12.53, 0.35, [P([R("Deterioro ambiental en Papantla por la deforestación", False, INK2, 12)], align=PP_ALIGN.CENTER, space_after=0)], font_name=HAND)
txt_box(s, 0.4, 1.02, 12.53, 0.3, [P([R("Raíces = causas   •   Tronco = deforestación   •   Ramas = consecuencias   •   Copa = soluciones", False, MUTED, 9)], align=PP_ALIGN.CENTER, space_after=0)], font_name=HAND)
# --- COPA (arriba, soluciones) ---
txt_box(s, 0.4, 1.42, 1.9, 0.3, [P([R("COPA", True, GREEN_D, 10)], space_after=0)], font_name=HAND)
copa = ["Reforestación", "Vainilla con sombra", "Silvopastoriles"]
for i, t in enumerate(copa):
    x = 2.45 + i*2.87
    rect(s, x, 1.42, 2.7, 0.75, fill=GREEN_L, line=GREEN, lw=1.25, radius=True)
    txt_box(s, x+0.08, 1.42, 2.54, 0.75, [P([R(t, True, GREEN_D, 11)], align=PP_ALIGN.CENTER, space_after=0)], valign=MSO_ANCHOR.MIDDLE, font_name=HAND)
# --- TRONCO (centro) ---
rect(s, 5.16, 2.70, 3.0, 1.15, fill=BROWN, line=None, radius=True)
txt_box(s, 5.26, 2.70, 2.8, 1.15, [
    P([R("DEFORESTACIÓN", True, WHITE, 12)], align=PP_ALIGN.CENTER, space_after=1),
    P([R("EN PAPANTLA", True, WHITE, 12)], align=PP_ALIGN.CENTER, space_after=3),
    P([R("solo queda 9% de bosque", False, RGBColor(0xF5,0xE8,0xD8), 9)], align=PP_ALIGN.CENTER, space_after=0),
], valign=MSO_ANCHOR.MIDDLE, font_name=HAND)
line_shape(s, 6.66, 2.17, 6.66, 2.70, color=BROWN, lw=2.5)
line_shape(s, 6.66, 3.85, 6.66, 6.05, color=BROWN, lw=2.5)
# --- RAMAS (lados, consecuencias) - solo palabras cortas ---
txt_box(s, 0.4, 2.28, 3.9, 0.3, [P([R("RAMAS - CONSECUENCIAS", True, GREEN_D, 9)], space_after=0)], font_name=HAND)
txt_box(s, 9.03, 2.28, 3.9, 0.3, [P([R("RAMAS - CONSECUENCIAS", True, GREEN_D, 9)], align=PP_ALIGN.RIGHT, space_after=0)], font_name=HAND)
left = ["Pérdida de biodiversidad", "Erosión del suelo", "Falta de agua"]
right = ["Más CO2 y calor", "Daño a la comunidad", "Pérdidas económicas"]
for i, t in enumerate(left):
    y = 2.58 + i*1.20
    rect(s, 0.4, y, 3.9, 0.95, fill=WHITE, line=GREEN, lw=1.25, radius=True)
    txt_box(s, 0.48, y, 3.74, 0.95, [P([R(t, True, INK, 11)], align=PP_ALIGN.CENTER, space_after=0)], valign=MSO_ANCHOR.MIDDLE, font_name=HAND)
    line_shape(s, 4.30, y+0.47, 5.16, 3.27, color=GREEN, lw=1.5)
for i, t in enumerate(right):
    y = 2.58 + i*1.20
    rect(s, 9.03, y, 3.9, 0.95, fill=WHITE, line=GREEN, lw=1.25, radius=True)
    txt_box(s, 9.11, y, 3.74, 0.95, [P([R(t, True, INK, 11)], align=PP_ALIGN.CENTER, space_after=0)], valign=MSO_ANCHOR.MIDDLE, font_name=HAND)
    line_shape(s, 8.16, 3.27, 9.03, y+0.47, color=GREEN, lw=1.5)
# --- SUELO ---
line_shape(s, 0.4, 6.05, 12.93, 6.05, color=BROWN, lw=2)
txt_box(s, 0.4, 6.08, 1.2, 0.25, [P([R("SUELO", True, BROWN, 8)], space_after=0)], font_name=HAND)
# --- RAÍCES (abajo, causas) ---
txt_box(s, 0.4, 6.32, 2.2, 0.28, [P([R("RAÍCES - CAUSAS", True, BROWN, 9)], space_after=0)], font_name=HAND)
roots = ["Ganadería\nextensiva", "Agricultura\ntemporal", "Tala ilegal", "Asentamientos", "Sin ordenamiento"]
for i, t in enumerate(roots):
    x = 0.4 + i*2.55
    rect(s, x, 6.62, 2.35, 0.72, fill=BROWN_L, line=BROWN, lw=1.25, radius=True)
    txt_box(s, x+0.06, 6.62, 2.23, 0.72, [P([R(t, True, BROWN, 10)], align=PP_ALIGN.CENTER, space_after=0, line_spacing=1.05)], valign=MSO_ANCHOR.MIDDLE, font_name=HAND)
    line_shape(s, x+1.17, 6.05, x+1.17, 6.62, color=BROWN, lw=1.25)
notes(s, "Diagrama de árbol en una sola diapositiva entera. Tronco: deforestación en Papantla (solo queda 9% de bosque). Raíces: 5 causas. Ramas: 6 consecuencias con palabras cortas. Copa: 3 soluciones. La explicación de cada rama está en la siguiente diapositiva.")

# ============================================================ 12 EXPLICACIÓN DIAGRAMA
s = add_slide(); header(s, 12, "TAREA 3  •  EXPLICACIÓN DEL DIAGRAMA", "Cómo se lee el diagrama, rama por rama", "Cada rama es una consecuencia directa de perder la selva en Papantla. Las raíces explican por qué ocurre.")
footer(s)
items = [
    ("🌿 Biodiversidad", "La selva mediana subperennifolia guarda especies que no viven en potreros. Al fragmentarse, se pierden polinizadores (clave para la vainilla), aves, insectos y la pesca costera que depende de manglares y selvas inundables."),
    ("🪨 Suelo y erosión", "Las raíces sujetan la tierra. Sin bosque, la lluvia arrastra el suelo fértil, los acahuales se degradan y los cultivos rinden menos. Es un círculo: menos suelo → más presión para abrir nueva selva."),
    ("💧 Agua", "El bosque capta lluvia, recarga manantiales y regula ríos (Tecolutla, Cazones). Deforestar = menos agua en secas, inundaciones en lluvias y mayor costo para llevar agua a las comunidades."),
    ("🌡️ Clima local y CO₂", "Los árboles guardan carbono. Al talarlos y quemarlos se libera CO₂ (GFW: 200 ha ≈ 95 kt CO₂ en Papantla) y se pierde la sombra y la humedad que refrescan el ambiente."),
    ("🏘️ Sociedad y cultura", "Las comunidades totonacas, la zona de El Tajín y la vainilla dependen del bosque. Perderlo afecta identidad, salud (calor, humo, agua) y la vida de los ejidos."),
    ("💰 Economía", "Agricultura de temporal y pesca se vuelven vulnerables; los desastres (inundaciones, sequías) cuestan más que conservar el bosque."),
]
for i, (t, b) in enumerate(items):
    col = i % 3; row = i // 3
    x = 0.55 + col*4.18; y = 1.55 + row*2.05
    rect(s, x, y, 3.95, 1.85, fill=WHITE, line=LINE, lw=0.75, radius=True)
    txt_box(s, x+0.2, y+0.12, 3.55, 0.35, [P([R(t, True, INK, 11)], space_after=0)])
    txt_box(s, x+0.2, y+0.5, 3.55, 1.2, [P([R(b, False, INK2, 9.5)], space_after=0, line_spacing=1.12)])
rect(s, 0.55, 5.85, 12.23, 0.95, fill=BROWN_L, line=BROWN, lw=0.75, radius=True)
txt_box(s, 0.8, 5.95, 11.7, 0.75, [
    P([R("Raíces (causas): ", True, INK, 10.5), R("ganadería extensiva, agricultura temporal, tala clandestina, asentamientos y falta de ordenamiento. Si no se atacan las raíces, podar las ramas (limpiar consecuencias) no sirve: el árbol vuelve a crecer.", False, INK2, 10.5)], space_after=0, line_spacing=1.12),
])
notes(s, "Explicación de cada rama del diagrama con evidencia local de Papantla. Insiste en la lógica causa-efecto: raíces causan deforestación (tronco), que produce las 6 consecuencias (ramas).")

# ============================================================ 13 SOLUCIONES
s = add_slide(); header(s, 13, "TAREA 3  •  SOLUCIONES LOCALES", "Soluciones para Papantla: de las ramas a la copa", "Atacar las raíces y fortalecer la copa: producir sin deforestar.")
footer(s)
sols = [
    ("🌱 Reforestar con nativas", "Selva mediana subperennifolia y especies locales en laderas, ríos y corredores. CONAFOR y ejidos ya tienen programas de reforestación.", GREEN),
    ("🌿 Vainilla bajo sombra", "La vainilla totonaca necesita sombra de árboles: agroforestería que paga al cuidar el bosque.", GREEN),
    ("🐄 Silvopastoriles", "Árboles dentro de potreros: sombra, forraje y suelo vivo sin tumbar toda la selva.", BROWN),
    ("💧 Proteger agua y suelo", "Restaurar riberas de ríos, evitar roza-tumba-quema y cuidar manantiales.", BLUE),
    ("📜 Ordenamiento y vigilancia", "Plan territorial, permisos de tala y vigilancia contra la tala clandestina.", AMBER),
    ("🎓 Educación ambiental", "Escuelas y ejidos: conocer la huella hídrica y de carbono para cuidar el bosque local.", TEAL),
]
for i, (t, b, col) in enumerate(sols):
    c = i % 3; r = i // 3
    x = 0.55 + c*4.18; y = 1.55 + r*2.05
    rect(s, x, y, 3.95, 1.85, fill=WHITE, line=LINE, lw=0.75, radius=True)
    rect(s, x, y, 3.95, 0.06, fill=col, line=None)
    txt_box(s, x+0.2, y+0.18, 3.55, 0.4, [P([R(t, True, INK, 11)], space_after=0)])
    txt_box(s, x+0.2, y+0.6, 3.55, 1.1, [P([R(b, False, INK2, 10)], space_after=0, line_spacing=1.12)])
rect(s, 0.55, 5.85, 12.23, 0.95, fill=GREEN_L, line=GREEN, lw=0.75, radius=True)
txt_box(s, 0.8, 5.95, 11.7, 0.75, [
    P([R("Pago por servicios ambientales (CONAFOR): ", True, INK, 10.5), R("pagar a ejidos y comunidades por conservar bosque, agua y carbono. Así el bosque vale más en pie que tumbado.", False, INK2, 10.5)], space_after=0, line_spacing=1.12),
])
notes(s, "Soluciones locales realistas para Papantla: reforestación nativa, vainilla bajo sombra (producto emblemático totonaco), silvopastoriles, protección de cuencas, ordenamiento y educación. El pago por servicios ambientales de CONAFOR es el mecanismo para que conservar sea rentable.")

# ============================================================ 14 CONCLUSIONES Y FUENTES
s = add_slide(); header(s, 14, "CIERRE  •  CONCLUSIONES Y FUENTES", "Conclusiones y fuentes", "Lo aprendido en la tarea 2 (huellas) aplicado a la tarea 3 (Papantla).")
footer(s)
rect(s, 0.55, 1.55, 6.0, 3.1, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 0.8, 1.68, 5.5, 0.35, [P([R("CONCLUSIONES", True, GREEN, 9)], space_after=0)])
txt_box(s, 0.8, 2.05, 5.5, 2.4, bullets([
    ("Huellas: ", "HH = verde+azul+gris; HC = dato × factor. En la plataforma, la dieta y el consumo mandan."),
    ("Ejercicios: ", "2 680 L/día de agua y 3.59 t CO₂e/año de carbono (promedio de México)."),
    ("Papantla: ", "solo queda 9 % de bosque; la ganadería y la agricultura temporal son las raíces."),
    ("Diagrama: ", "causas → deforestación → 6 consecuencias → soluciones en la copa."),
], size=10))
rect(s, 6.78, 1.55, 6.0, 3.1, fill=WHITE, line=LINE, lw=0.75, radius=True)
txt_box(s, 7.03, 1.68, 5.5, 0.35, [P([R("FUENTES CONSULTADAS", True, GREEN, 9)], space_after=0)])
txt_box(s, 7.03, 2.05, 5.5, 2.4, [
    P([R("• Water Footprint Network — metodología y calculadora personal (waterfootprint.org). ISO 14046.", False, INK2, 8.5)], space_after=3, line_spacing=1.1),
    P([R("• GHG Protocol; ISO 14064/14067. SEMARNAT/INECC México: factor eléctrico SEN 2024 (0.444 kg/kWh), gasolina 2.332 kg/L, RENE e INEGYCEI.", False, INK2, 8.5)], space_after=3, line_spacing=1.1),
    P([R("• CONAFOR / Sistema Nacional de Monitoreo Forestal: Veracruz 2001–2018 (239 768 ha; 13 320 ha/año).", False, INK2, 8.5)], space_after=3, line_spacing=1.1),
    P([R("• Global Forest Watch: tablero Papantla (13 kha bosque natural 2020, 9 %; pérdida 200 ha ≈ 95 kt CO₂).", False, INK2, 8.5)], space_after=3, line_spacing=1.1),
    P([R("• INEGI / SIAP / Univ. Veracruzana: uso de suelo de Papantla (1 458.5 km²; 9 % vegetación) y producción (maíz, plátano, bovinos).", False, INK2, 8.5)], space_after=0, line_spacing=1.1),
])
rect(s, 0.55, 4.85, 12.23, 1.95, fill=INK, line=None, radius=True)
txt_box(s, 0.8, 5.0, 11.7, 1.65, [
    P([R("PARA ENTREGAR", True, RGBColor(0x8E,0xC8,0xFF), 8.5)], space_after=4),
    P([R("Esta presentación responde la tarea 2 (investigación + 2 ejercicios en plataforma digital) y la tarea 3 (diagrama de árbol completo en la diapositiva 11, listo para copiar a mano o imprimir). Los ejercicios son reproducibles en las plataformas citadas con los datos de tu dieta, tu recibo de luz (kWh CFE) y tus litros de gasolina.", False, WHITE, 10.5)], space_after=4, line_spacing=1.15),
    P([R("¡Gracias!  •  Papantla, Veracruz", True, RGBColor(0xC0,0xCD,0xE2), 9.5)], space_after=0),
])
notes(s, "Cierre. Resume ambas tareas y lista las fuentes oficiales usadas. Recuerda al profesor que el diagrama de la diapositiva 11 está en formas editables y puede copiarse a mano en el cuaderno.")

prs.save(OUT)
print(f"PPTX guardado: {OUT}  ({len(prs.slides.__iter__.__self__._sldIdLst)} diapositivas)")
