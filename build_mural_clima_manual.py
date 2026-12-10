from PIL import Image, ImageDraw, ImageFont
import os, math, random

ROOT=os.path.dirname(os.path.abspath(__file__))
W,H=2800,3960
PNG=os.path.join(ROOT,"Diseno_Periodico_Mural_Calentamiento_Global_Manual.png")
PDF=os.path.join(ROOT,"Diseno_Periodico_Mural_Calentamiento_Global_Manual.pdf")
FONT_DIR="/usr/share/fonts/truetype/dejavu/"
REG=ImageFont.truetype(FONT_DIR+"DejaVuSans.ttf",24)

INK=(23,25,29); BOARD=(25,28,33); BOARD2=(34,39,44); BLUE=(46,112,184); LBLUE=(174,216,244)
PALE=(247,247,239); WHITE=(255,255,255); DEEP=(31,73,112); GREEN=(61,130,88)
ORANGE=(239,155,64); GOLD=(248,204,76); GRAY=(210,218,221); DARK=(35,49,57); RED=(180,73,66); MUTED=(134,148,148)
img=Image.new("RGB",(W,H),(225,222,210)); d=ImageDraw.Draw(img)

def f(sz,b=False): return ImageFont.truetype(FONT_DIR+("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"),sz)
def rr(xy,r,fill,outline=None,width=1): d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)
def text(x,y,t,sz,color=INK,b=False,anchor=None,stroke=0,stroke_fill=None): d.text((x,y),t,font=f(sz,b),fill=color,anchor=anchor,stroke_width=stroke,stroke_fill=stroke_fill)
def center(cx,y,t,sz,color=INK,b=False): text(cx,y,t,sz,color,b,"mt")
def wrap(t,ft,maxw):
    lines=[]; line=""
    for word in t.split():
        test=(line+" "+word).strip()
        if d.textlength(test,font=ft)<=maxw or not line: line=test
        else: lines.append(line); line=word
    if line: lines.append(line)
    return lines
def para(x,y,t,maxw,sz=29,color=INK,b=False,leading=None,maxlines=None):
    ft=f(sz,b); lines=wrap(t,ft,maxw); leading=leading or int(sz*1.42)
    if maxlines: lines=lines[:maxlines]
    for i,line in enumerate(lines): d.text((x,y+i*leading),line,font=ft,fill=color)
    return y+len(lines)*leading

def star(cx,cy,r,fill=LBLUE,outline=WHITE):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rad=r if i%2==0 else r*.43
        pts.append((cx+math.cos(a)*rad,cy+math.sin(a)*rad))
    d.polygon(pts,fill=fill,outline=outline)

def rosette(cx,cy,r,base=BLUE):
    # Folded paper fan rosette with alternating blue radial wedges.
    for i in range(16):
        a0=2*math.pi*i/16; a1=2*math.pi*(i+1)/16
        p0=(cx,cy); p1=(cx+math.cos(a0)*r,cy+math.sin(a0)*r); p2=(cx+math.cos(a1)*r,cy+math.sin(a1)*r)
        fill=(111,174,220) if i%2==0 else (197,226,246)
        d.polygon([p0,p1,p2],fill=fill,outline=WHITE)
        d.line([cx,cy,p1[0],p1[1]],fill=(238,246,250),width=3)
    d.ellipse((cx-r*.22,cy-r*.22,cx+r*.22,cy+r*.22),fill=DEEP,outline=WHITE,width=5)

def tape(x,y,w=150):
    # tiny blue paper tape at the top of a clipping
    d.polygon([(x,y),(x+w,y+5),(x+w-12,y+45),(x+10,y+40)],fill=(146,196,228),outline=WHITE)

def card(x,y,w,h,title,accent=BLUE,tilt=False):
    # white cut-out note pinned to the black board
    rr((x+10,y+14,x+w+10,y+h+14),15,(10,12,15))
    rr((x,y,x+w,y+h),15,PALE,(205,211,209),4)
    d.rectangle((x,y,x+w,y+82),fill=accent)
    text(x+30,y+17,title,34,WHITE,True)
    tape(x+w//2-75,y-18)

def arrow(x1,y1,x2,y2,color=ORANGE,width=12,head=25):
    d.line((x1,y1,x2,y2),fill=color,width=width)
    a=math.atan2(y2-y1,x2-x1)
    p1=(x2-head*math.cos(a-.55),y2-head*math.sin(a-.55)); p2=(x2-head*math.cos(a+.55),y2-head*math.sin(a+.55))
    d.polygon([(x2,y2),p1,p2],fill=color)

def sun(cx,cy,r):
    for a in range(0,360,45):
        an=math.radians(a); d.line((cx+math.cos(an)*r*1.25,cy+math.sin(an)*r*1.25,cx+math.cos(an)*r*1.55,cy+math.sin(an)*r*1.55),fill=GOLD,width=12)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=GOLD,outline=ORANGE,width=8)

def earth(cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(72,161,195),outline=(220,241,250),width=14)
    # simple continents
    d.polygon([(cx-r*.72,cy-r*.45),(cx-r*.42,cy-r*.72),(cx-r*.2,cy-r*.46),(cx-r*.28,cy-r*.2),(cx-r*.02,cy-r*.06),(cx-r*.2,cy+r*.1),(cx-r*.34,cy+r*.55),(cx-r*.56,cy+r*.38)],fill=(101,165,103))
    d.polygon([(cx+r*.02,cy-r*.60),(cx+r*.42,cy-r*.48),(cx+r*.72,cy-r*.22),(cx+r*.54,cy),(cx+r*.76,cy+r*.22),(cx+r*.44,cy+r*.44),(cx+r*.22,cy+r*.35),(cx+r*.05,cy+r*.60),(cx-r*.08,cy+r*.30),(cx+r*.1,cy+r*.07)],fill=(122,180,111))
    d.ellipse((cx-r-38,cy-r-38,cx+r+38,cy+r+38),outline=(118,199,219),width=10)

def smoke(cx,cy):
    # simple cut-out factory
    d.rectangle((cx-95,cy-10,cx+95,cy+105),fill=(208,218,218),outline=DEEP,width=6)
    d.polygon([(cx-95,cy-10),(cx-45,cy-55),(cx-45,cy-10),(cx+5,cy-48),(cx+5,cy-10),(cx+95,cy-10)],fill=(208,218,218),outline=DEEP)
    d.rectangle((cx+45,cy-105,cx+78,cy-12),fill=(165,177,180),outline=DEEP,width=5)
    for xx in [-55,-5,45]: d.rectangle((cx+xx,cy+35,cx+xx+25,cy+64),fill=GOLD)
    for dx,dy in [(-12,-145),(15,-173),(47,-146)]: d.ellipse((cx+dx-22,cy+dy-20,cx+dx+22,cy+dy+20),fill=(208,216,217),outline=(150,162,164),width=3)

def simple_icon(kind,cx,cy,s=1):
    if kind=="tree":
        d.rectangle((cx-12*s,cy+18*s,cx+12*s,cy+86*s),fill=(123,86,55))
        for ox,oy,rad in [(-37,0,47),(35,-13,52),(0,-49,58)]: d.ellipse((cx+(ox-rad)*s,cy+(oy-rad)*s,cx+(ox+rad)*s,cy+(oy+rad)*s),fill=(103,166,102),outline=DEEP,width=4)
    elif kind=="car":
        d.rounded_rectangle((cx-82*s,cy-10*s,cx+82*s,cy+43*s),radius=int(14*s),fill=RED,outline=DEEP,width=5)
        d.polygon([(cx-47*s,cy-10*s),(cx-20*s,cy-45*s),(cx+30*s,cy-45*s),(cx+56*s,cy-10*s)],fill=(233,239,230),outline=DEEP)
        for xx in [-50,50]: d.ellipse((cx+(xx-15)*s,cy+30*s,cx+(xx+15)*s,cy+60*s),fill=INK)
    elif kind=="leaf":
        d.ellipse((cx-65*s,cy-34*s,cx+65*s,cy+34*s),fill=(118,177,104),outline=DEEP,width=4)
        d.line((cx-46*s,cy+22*s,cx+48*s,cy-25*s),fill=DEEP,width=5)
    elif kind=="drop":
        d.polygon([(cx,cy-76*s),(cx-52*s,cy+5*s),(cx-38*s,cy+53*s),(cx,cy+78*s),(cx+38*s,cy+53*s),(cx+52*s,cy+5*s)],fill=(112,190,215),outline=DEEP)
    elif kind=="thermo":
        d.rounded_rectangle((cx-19*s,cy-75*s,cx+19*s,cy+45*s),radius=int(15*s),fill=WHITE,outline=DEEP,width=5)
        d.ellipse((cx-39*s,cy+24*s,cx+39*s,cy+102*s),fill=RED,outline=DEEP,width=5)
        d.rectangle((cx-8*s,cy-10*s,cx+8*s,cy+52*s),fill=RED)
    elif kind=="sun":
        for a in range(0,360,45):
            ang=math.radians(a)
            d.line((cx+math.cos(ang)*28*s,cy+math.sin(ang)*28*s,cx+math.cos(ang)*43*s,cy+math.sin(ang)*43*s),fill=GOLD,width=max(3,int(6*s)))
        d.ellipse((cx-25*s,cy-25*s,cx+25*s,cy+25*s),fill=GOLD,outline=DEEP,width=4)

# Warm wall around a charcoal black bulletin board.
# board texture: subtle chalk flecks and soft grain
rr((45,45,W-45,H-45),38,(191,188,177))
d.rounded_rectangle((70,70,W-70,H-70),radius=28,fill=BOARD,outline=(84,91,99),width=16)
random.seed(12)
for _ in range(15000):
    x=random.randint(82,W-82); y=random.randint(82,H-82)
    c=random.choice([(31,34,39),(29,33,38),(39,43,48),(42,45,49)])
    d.point((x,y),fill=c)
# blue-and-white paper rosettes + silver-blue stars on the edges
for cx,cy,r in [(210,180,112),(2580,205,92),(160,3750,105),(2630,3730,112),(470,360,58),(2350,3550,55)]: rosette(cx,cy,r)
for cx,cy,r in [(130,610,50),(2670,640,46),(140,1550,44),(2660,1510,44),(140,2620,45),(2660,2580,45),(450,3850,42),(2350,3850,42),(720,125,34),(2080,125,34)]: star(cx,cy,r,fill=(83,139,207),outline=(225,238,246))
# outer blue paper strips
for y in [440,1460,2590,3290]:
    d.line((100,y,165,y+18),fill=LBLUE,width=10); d.line((2635,y+18,2700,y),fill=LBLUE,width=10)

# Main headline, layered like blue and white paper letters.
center(W//2,115,"PERIÓDICO MURAL  •  DETERIORO AMBIENTAL GLOBAL",30,(180,216,241),True)
text(W//2,175,"CALENTAMIENTO GLOBAL",102,WHITE,True,anchor="mt",stroke=5,stroke_fill=(80,143,210))
center(W//2,315,"EFECTO INVERNADERO Y CAMBIO CLIMÁTICO",43,(181,216,243),True)

# Top row: two clippings and an illustrated greenhouse-effect cutout.
card(130,500,735,910,"¿QUÉ ESTÁ PASANDO?",accent=BLUE)
text(175,615,"Calentamiento global",32,DEEP,True)
para(175,670,"Es el aumento sostenido de la temperatura media del planeta.",640,29,INK,False,41)
text(175,865,"Cambio climático",32,DEEP,True)
para(175,920,"Son cambios duraderos en temperatura, lluvias, vientos y océanos. El calentamiento actual es uno de sus principales impulsores.",640,29,INK,False,41)
rr((170,1220,830,1350),18,(221,235,245),outline=(176,202,220),width=2)
text(205,1240,"No son sinónimos:",27,DEEP,True)
text(205,1285,"uno es el aumento de temperatura;",24,INK,False)
text(205,1317,"el otro incluye cambios del clima.",24,INK,False)

card(1935,500,735,910,"EFECTO INVERNADERO",accent=GREEN)
text(1980,615,"Natural",32,GREEN,True)
para(1980,670,"La atmósfera deja pasar la luz solar. La Tierra devuelve parte de esa energía como calor y algunos gases retienen una parte: así el planeta se mantiene habitable.",640,28,INK,False,40)
text(1980,1000,"Intensificado por las personas",29,RED,True)
para(1980,1050,"Al quemar carbón, petróleo y gas, talar bosques y producir alimentos, aumentan CO₂, CH₄ y N₂O. Se atrapa más calor del necesario.",640,27,INK,False,38)

# Center diagram on a pinned white sheet
rr((910,505,1890,1410),20,(11,13,16))
rr((895,490,1875,1395),20,PALE,(219,221,213),4)
tape(1320,470,140)
center(1385,520,"ASÍ SE RETIENE EL CALOR",31,DEEP,True)
sun(1080,710,62); earth(1390,900,235)
arrow(1145,770,1250,820,GOLD,12,28)
arrow(1390,650,1390,575,ORANGE,12,25)
arrow(1485,650,1560,590,ORANGE,11,24)
arrow(1600,745,1550,800,RED,11,24)
# gas labels on the atmosphere
for cx,cy,label in [(1115,945,"CO₂"),(1655,920,"CH₄"),(1120,1110,"N₂O")]:
    d.ellipse((cx-46,cy-32,cx+46,cy+32),fill=WHITE,outline=GREEN,width=4)
    center(cx,cy-17,label,21,DEEP,True)
center(1385,1195,"La capa de gases deja escapar parte del calor",23,INK,True)
center(1385,1230,"y devuelve otra parte hacia la superficie.",23,INK,True)

# Relationship strip
rr((130,1485,2670,1715),25,(34,79,117),outline=(146,188,220),width=4)
center(1400,1512,"LA RELACIÓN EN CADENA",28,(194,225,246),True)
center(1400,1560,"Más GEI  →  más calor retenido  →  calentamiento global  →  cambios del clima",38,WHITE,True)
center(1400,1630,"Las actividades humanas aumentan los gases y alteran el equilibrio natural.",25,(218,234,242),False)

# Causes section: three pinned paper notes
center(1400,1750,"¿DE DÓNDE SALEN LOS GASES?",38,WHITE,True)
causes=[
    (130,"COMBUSTIBLES FÓSILES","Electricidad, autos, camiones y aviones que usan carbón, petróleo o gas liberan CO₂.","car",BLUE,"Ahorro de energía y transporte público reducen emisiones."),
    (1025,"DEFORESTACIÓN","Al talar o quemar bosques se libera carbono y quedan menos árboles para absorber CO₂.","tree",GREEN,"Cuidar y restaurar bosques ayuda a capturar carbono."),
    (1920,"AGRICULTURA E INDUSTRIA","Ganadería, fertilizantes, fábricas y residuos emiten metano, N₂O y otros gases.","leaf",ORANGE,"Producción eficiente y menos desperdicio reducen GEI."),
]
for x,title,body,kind,accent,tip in causes:
    card(x,1820,750,640,title,accent=accent)
    simple_icon(kind,x+145,2025,1.0)
    para(x+270,1945,body,450,27,INK,False,38)
    rr((x+35,2305,x+715,2415),15,(221,235,245),outline=(176,202,220),width=2)
    text(x+58,2320,"¿QUÉ AYUDA?",22,DEEP,True)
    para(x+58,2353,tip,630,22,INK,False,29,2)

# Consequences as small clipped articles with big paper icons
center(1400,2510,"¿QUÉ CONSECUENCIAS SE OBSERVAN?",38,WHITE,True)
impacts=[
    (130,"OLAS DE CALOR","Más días muy calurosos y sequías en algunas regiones.","thermo",ORANGE,"Aumenta el estrés por calor y la falta de agua."),
    (765,"LLUVIAS EXTREMAS","Más riesgo de inundaciones y deslaves.","drop",BLUE,"Se dañan hogares, caminos y cosechas."),
    (1400,"HIELO Y OCÉANOS","Retroceden glaciares y sube el nivel del mar.","water",DEEP,"Afecta reservas de agua dulce y zonas costeras."),
    (2035,"NATURALEZA Y SALUD","Ecosistemas, cultivos y comunidades bajo presión.","tree",GREEN,"Las especies cambian su hábitat y distribución."),
]
for x,title,body,kind,accent,note in impacts:
    card(x,2580,600,570,title,accent=accent)
    simple_icon(kind,x+300,2765,.66)
    para(x+42,2885,body,510,25,INK,False,35,3)
    rr((x+25,3020,x+575,3120),14,(228,239,245),outline=(185,210,224),width=2)
    para(x+45,3040,note,510,21,DEEP,False,29,2)

# Actions along the bottom, styled as school-paper labels.
rr((130,3235,2670,3785),22,(239,243,235),outline=(167,197,176),width=4)
d.rectangle((130,3235,2670,3315),fill=GREEN)
text(175,3252,"¿QUÉ PODEMOS HACER?",38,WHITE,True)
actions=[
    (180,"AHORRA ENERGÍA","Apaga lo que no usas; elige equipos eficientes.","sun"),
    (815,"MUÉVETE MEJOR","Camina, usa bici o transporte público.","car"),
    (1450,"CUIDA LOS BOSQUES","Protege árboles y planta especies nativas.","tree"),
    (2085,"REDUCE RESIDUOS","Reutiliza, repara, separa y compra menos.","leaf"),
]
for x,title,body,kind in actions:
    d.ellipse((x,3370,x+96,3466),fill=BLUE,outline=WHITE,width=5)
    simple_icon(kind,x+48,3418,.28)
    text(x+120,3370,title,25,DEEP,True)
    para(x+120,3418,body,420,22,INK,False,31,3)
center(1400,3615,"Proteger el clima también es cuidar el agua, la salud y la vida.",27,DEEP,True)
center(1400,3675,"Ciencia  •  Responsabilidad  •  Acción colectiva",23,MUTED,False)

img.save(PNG,dpi=(240,240),optimize=True)
img.save(PDF,"PDF",resolution=240.0)
print("PNG:",PNG,os.path.getsize(PNG))
print("PDF:",PDF,os.path.getsize(PDF))
