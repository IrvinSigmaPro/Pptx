from PIL import Image, ImageDraw, ImageFont
import math, os, textwrap

ROOT=os.path.dirname(os.path.abspath(__file__))
W,H=2800,3960
OUT=os.path.join(ROOT,"Diseno_Periodico_Mural_Calentamiento_Global.png")
PDF=os.path.join(ROOT,"Diseno_Periodico_Mural_Calentamiento_Global.pdf")
FONT_DIR="/usr/share/fonts/truetype/dejavu/"
REG=FONT_DIR+"DejaVuSans.ttf"
BOLD=FONT_DIR+"DejaVuSans-Bold.ttf"

# School mural palette: paper, forest green, warm sun and ocean blue.
PAPER=(248,246,235); INK=(27,48,42); GREEN=(40,112,78); DEEP=(24,71,57)
LEAF=(97,157,105); PALE=(229,239,224); BLUE=(74,155,184); DEEPBLUE=(37,100,135)
SKY=(222,240,243); ORANGE=(235,145,65); GOLD=(248,198,88); CORAL=(202,91,68)
WHITE=(255,255,255); MUTED=(82,102,94); BROWN=(116,81,52); LGRAY=(235,232,218)
img=Image.new("RGB",(W,H),PAPER)
d=ImageDraw.Draw(img)

def font(size,bold=False): return ImageFont.truetype(BOLD if bold else REG,size)
def rounded(rect,r,fill,outline=None,width=1): d.rounded_rectangle(rect,radius=r,fill=fill,outline=outline,width=width)
def txt(x,y,text,size,color=INK,bold=False,anchor=None): d.text((x,y),text,font=font(size,bold),fill=color,anchor=anchor)
def wrap_lines(text, f, max_width):
    words=text.split(); lines=[]; line=""
    for word in words:
        trial=(line+" "+word).strip()
        if d.textlength(trial,font=f)<=max_width or not line: line=trial
        else: lines.append(line); line=word
    if line: lines.append(line)
    return lines
def paragraph(x,y,text,width,size=34,color=INK,bold=False,leading=None,maxlines=None):
    f=font(size,bold); lines=wrap_lines(text,f,width); leading=leading or int(size*1.42)
    if maxlines: lines=lines[:maxlines]
    for i,line in enumerate(lines): d.text((x,y+i*leading),line,font=f,fill=color)
    return y+len(lines)*leading
def center(cx,y,text,size,color=INK,bold=False): txt(cx,y,text,size,color,bold,anchor="mt")
def card(x,y,w,h,title,fill=WHITE,outline=(212,222,209),accent=GREEN):
    # soft shadow and paper card
    rounded((x+7,y+10,x+w+7,y+h+10),28,(231,228,214))
    rounded((x,y,x+w,y+h),28,fill,outline,3)
    d.rounded_rectangle((x,y,x+15,y+h),radius=7,fill=accent)
    txt(x+38,y+28,title,38,DEEP,True)

def arrow(points,color=ORANGE,width=15,head=30):
    d.line(points,fill=color,width=width,joint="curve")
    x1,y1=points[-2]; x2,y2=points[-1]; ang=math.atan2(y2-y1,x2-x1)
    p1=(x2-head*math.cos(ang-0.55),y2-head*math.sin(ang-0.55))
    p2=(x2-head*math.cos(ang+0.55),y2-head*math.sin(ang+0.55))
    d.polygon([(x2,y2),p1,p2],fill=color)

def sun(cx,cy,r=95):
    for a in range(0,360,45):
        ang=math.radians(a)
        d.line((cx+math.cos(ang)*r*1.28,cy+math.sin(ang)*r*1.28,cx+math.cos(ang)*r*1.65,cy+math.sin(ang)*r*1.65),fill=GOLD,width=18)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=GOLD,outline=ORANGE,width=8)

def earth(cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=BLUE,outline=DEEPBLUE,width=10)
    # stylized land masses clipped by the globe mask
    mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask); md.ellipse((cx-r+6,cy-r+6,cx+r-6,cy+r-6),fill=255)
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    ld.polygon([(cx-r*.73,cy-r*.45),(cx-r*.46,cy-r*.69),(cx-r*.24,cy-r*.50),(cx-r*.29,cy-r*.22),(cx-r*.08,cy-r*.12),(cx-r*.26,cy+r*.04),(cx-r*.31,cy+r*.36),(cx-r*.50,cy+r*.63),(cx-r*.70,cy+r*.28)],fill=LEAF)
    ld.polygon([(cx+r*.05,cy-r*.65),(cx+r*.37,cy-r*.54),(cx+r*.69,cy-r*.28),(cx+r*.53,cy-r*.06),(cx+r*.76,cy+r*.13),(cx+r*.52,cy+r*.45),(cx+r*.28,cy+r*.36),(cx+r*.13,cy+r*.63),(cx-r*.02,cy+r*.38),(cx+r*.11,cy+r*.10),(cx-r*.04,cy-r*.17)],fill=(118,169,105))
    ld.polygon([(cx+r*.55,cy+r*.56),(cx+r*.75,cy+r*.48),(cx+r*.84,cy+r*.65),(cx+r*.62,cy+r*.72)],fill=LEAF)
    img.paste(layer,(0,0),layer)
    # atmosphere rings
    d.ellipse((cx-r-58,cy-r-58,cx+r+58,cy+r+58),outline=(112,190,184),width=14)
    d.arc((cx-r-96,cy-r-96,cx+r+96,cy+r+96),195,345,fill=GREEN,width=8)

def leaf_icon(cx,cy,s=80,color=LEAF):
    d.ellipse((cx-s,cy-s*.55,cx+s,cy+s*.55),fill=color,outline=DEEP,width=5)
    d.line((cx-s*.68,cy+s*.32,cx+s*.65,cy-s*.32),fill=DEEP,width=5)

def factory(cx,cy,s=1):
    w=int(170*s); h=int(130*s); x=cx-w//2; y=cy-h//2
    d.rectangle((x,y+45*s,x+w,y+h),fill=(203,219,202),outline=DEEP,width=max(3,int(6*s)))
    d.polygon([(x,y+45*s),(x+38*s,y+15*s),(x+38*s,y+45*s),(x+75*s,y+17*s),(x+75*s,y+45*s),(x+w,y+45*s)],fill=(203,219,202),outline=DEEP)
    d.rectangle((x+110*s,y-30*s,x+139*s,y+48*s),fill=(166,178,159),outline=DEEP,width=max(3,int(5*s)))
    for dx in [28,70,112]: d.rectangle((x+dx*s,y+70*s,x+(dx+18)*s,y+92*s),fill=GOLD)

def car(cx,cy,s=1):
    d.rounded_rectangle((cx-100*s,cy-18*s,cx+100*s,cy+38*s),radius=int(20*s),fill=CORAL,outline=DEEP,width=max(3,int(5*s)))
    d.polygon([(cx-57*s,cy-18*s),(cx-28*s,cy-58*s),(cx+38*s,cy-58*s),(cx+70*s,cy-18*s)],fill=(248,210,162),outline=DEEP)
    for xx in [cx-60*s,cx+60*s]: d.ellipse((xx-18*s,cy+20*s,xx+18*s,cy+58*s),fill=INK)

def thermometer(cx,cy,s=1):
    d.rounded_rectangle((cx-22*s,cy-120*s,cx+22*s,cy+55*s),radius=int(22*s),fill=WHITE,outline=DEEP,width=max(4,int(7*s)))
    d.ellipse((cx-50*s,cy+22*s,cx+50*s,cy+122*s),fill=CORAL,outline=DEEP,width=max(4,int(7*s)))
    d.rounded_rectangle((cx-9*s,cy-45*s,cx+9*s,cy+70*s),radius=int(9*s),fill=CORAL)
    for i in range(4): d.line((cx+32*s,cy-80*s+i*34*s,cx+58*s,cy-80*s+i*34*s),fill=MUTED,width=max(3,int(5*s)))

def droplet(cx,cy,s=1,color=BLUE):
    pts=[(cx,cy-80*s),(cx-58*s,cy+5*s),(cx-45*s,cy+62*s),(cx,cy+90*s),(cx+45*s,cy+62*s),(cx+58*s,cy+5*s)]
    d.polygon(pts,fill=color,outline=DEEP)

def tree_icon(cx,cy,s=1):
    d.rectangle((cx-12*s,cy+20*s,cx+12*s,cy+100*s),fill=BROWN)
    for ox,oy,rr in [(-42,0,52),(34,-12,55),(0,-52,64)]:
        d.ellipse((cx+ox*s-rr*s,cy+oy*s-rr*s,cx+ox*s+rr*s,cy+oy*s+rr*s),fill=LEAF,outline=DEEP,width=max(3,int(4*s)))

def cloud(cx,cy,s=1,fill=WHITE,outline=BLUE):
    d.ellipse((cx-90*s,cy-10*s,cx-20*s,cy+50*s),fill=fill,outline=outline,width=max(3,int(5*s)))
    d.ellipse((cx-35*s,cy-50*s,cx+38*s,cy+50*s),fill=fill,outline=outline,width=max(3,int(5*s)))
    d.ellipse((cx+12*s,cy-16*s,cx+88*s,cy+50*s),fill=fill,outline=outline,width=max(3,int(5*s)))
    d.rectangle((cx-52*s,cy+10*s,cx+52*s,cy+48*s),fill=fill)
    d.line((cx-52*s,cy+48*s,cx+52*s,cy+48*s),fill=outline,width=max(3,int(5*s)))

# Background accents
for x,y,r,c in [(88,810,18,(219,203,150)),(2700,725,22,(199,219,188)),(95,2835,19,(198,225,224)),(2700,3080,18,(241,209,154))]:
    d.ellipse((x-r,y-r,x+r,y+r),fill=c)

# Header
rounded((100,85,2700,485),42,DEEP)
# sunburst accent + leaf decorations
sun(2500,210,68)
txt(190,130,"PERIÓDICO MURAL  •  DETERIORO AMBIENTAL GLOBAL",35,(199,225,202),True)
txt(190,190,"CALENTAMIENTO GLOBAL",112,WHITE,True)
txt(195,338,"Efecto invernadero y cambio climático",54,(238,231,204),False)

# Hero explanation cards
card(105,565,700,1030,"EFECTO NATURAL",PALE,accent=GREEN)
# sun and ray in left card
sun(235,750,55)
paragraph(125,855,"La luz del Sol atraviesa la atmósfera y calienta la superficie terrestre.",610,32,INK,False,45)
paragraph(125,1060,"La Tierra devuelve parte de esa energía como calor. Los gases de efecto invernadero retienen una parte: este proceso natural mantiene el planeta habitable.",610,31,INK,False,44)
rounded((130,1430,780,1530),18,(212,231,208))
txt(160,1452,"Sin efecto invernadero natural,",25,DEEP,True)
txt(160,1485,"la Tierra sería mucho más fría.",25,DEEP,True)

card(1995,565,700,1030,"CUANDO HAY EXCESO DE GEI",(255,239,220),outline=(241,212,176),accent=ORANGE)
factory(2145,760,.75); car(2440,760,.70)
paragraph(2020,855,"Al quemar carbón, petróleo y gas, talar bosques y producir alimentos, aumentan gases como CO₂, metano (CH₄) y óxido nitroso (N₂O).",620,30,INK,False,43)
paragraph(2020,1175,"Con más GEI se atrapa más calor del necesario. La temperatura promedio sube y se alteran lluvias, océanos y ecosistemas.",620,30,INK,False,43)
rounded((2020,1430,2660,1530),18,(251,223,198))
txt(2050,1452,"El calentamiento actual se debe",25,(126,66,42),True)
txt(2050,1485,"principalmente a actividades humanas.",25,(126,66,42),True)

# Central greenhouse diagram
center(1400,545,"¿CÓMO FUNCIONA EL EFECTO INVERNADERO?",36,DEEP,True)
# sun
sun(1060,790,72)
# solar path entering Earth
arrow([(1125,860),(1190,930),(1260,1000)],GOLD,15,34)
# Earth with atmosphere
earth(1400,1110,360)
# radiation arrows and trapped heat
arrow([(1400,760),(1400,650)],ORANGE,13,28)
arrow([(1510,760),(1585,680)],ORANGE,13,28)
arrow([(1630,900),(1570,970)],CORAL,13,30)
arrow([(1250,800),(1195,700)],ORANGE,12,26)
# gas molecule bubbles around atmosphere
for cx,cy,label in [(1070,1010,"CO₂"),(1710,980,"CH₄"),(1150,1300,"N₂O"),(1660,1260,"CO₂")]:
    d.ellipse((cx-54,cy-38,cx+54,cy+38),fill=WHITE,outline=GREEN,width=5)
    center(cx,cy-21,label,25,DEEP,True)
# Temperature feedback symbol and compact legend
rounded((905,1515,1895,1600),25,WHITE,outline=(207,220,205),width=3)
center(1400,1537,"La atmósfera retiene parte del calor que la Tierra emite.",25,DEEP,True)

# Cause-to-effect chain
rounded((105,1640,2695,1890),35,(41,105,83))
txt(160,1670,"LA CADENA",31,(205,231,205),True)
txt(160,1720,"Más GEI",45,WHITE,True)
center(700,1730,"→",58,GOLD,True)
txt(850,1720,"más calor",45,WHITE,True)
center(1400,1730,"→",58,GOLD,True)
txt(1530,1720,"calentamiento",45,WHITE,True)
center(2115,1730,"→",58,GOLD,True)
txt(2265,1720,"cambios del clima",38,WHITE,True)
txt(160,1810,"El exceso de gases refuerza el efecto invernadero y cambia el equilibrio del planeta.",30,(229,237,219),False)

# Causes and definitions panel
card(105,1950,1260,760,"¿DE DÓNDE SALEN LOS GEI?",WHITE,accent=GREEN)
# 3 cause rows with mini-icons
factory(235,2150,.52)
txt(350,2105,"Energía y transporte",31,DEEP,True)
paragraph(350,2150,"Electricidad fósil, autos, camiones y aviones liberan CO₂.",920,25,INK,False,34)
tree_icon(235,2365,.48)
txt(350,2325,"Deforestación",31,DEEP,True)
paragraph(350,2370,"Al talar o quemar, se libera carbono y quedan menos árboles para absorberlo.",920,25,INK,False,34)
leaf_icon(235,2580,55)
txt(350,2535,"Agricultura e industria",31,DEEP,True)
paragraph(350,2580,"Ganadería, fertilizantes y procesos industriales emiten metano, N₂O y otros gases.",920,25,INK,False,34)

card(1435,1950,1260,760,"CALENTAMIENTO ≠ CAMBIO CLIMÁTICO",SKY,outline=(193,220,225),accent=BLUE)
thermometer(1585,2225,.75)
txt(1700,2095,"Calentamiento global",31,DEEPBLUE,True)
paragraph(1700,2145,"Aumento sostenido de la temperatura promedio de la Tierra.",910,27,INK,False,38)
cloud(1575,2460,.75,WHITE,BLUE)
txt(1700,2355,"Cambio climático",31,DEEPBLUE,True)
paragraph(1700,2405,"Cambios duraderos en temperatura, lluvias, vientos y océanos. El calentamiento actual es uno de sus principales impulsores.",910,27,INK,False,38)

# Consequences
center(1400,2760,"¿QUÉ CONSECUENCIAS SE OBSERVAN?",38,DEEP,True)
impacts=[
    (105,"Olas de calor","Más días muy calurosos y sequías en algunas regiones.",ORANGE,"heat"),
    (765,"Lluvias extremas","Aumenta el riesgo de inundaciones y deslaves.",BLUE,"rain"),
    (1425,"Hielo y océanos","Retroceden glaciares y sube el nivel del mar.",DEEPBLUE,"water"),
    (2085,"Naturaleza y salud","Ecosistemas, cultivos y comunidades bajo presión.",GREEN,"leaf"),
]
for x,title,body,color,kind in impacts:
    rounded((x,2830,x+610,3315),28,WHITE,(220,225,215),3)
    if kind=="heat": sun(x+305,2940,56); thermometer(x+305,3065,.35)
    elif kind=="rain": cloud(x+305,2940,.55,SKY,BLUE); droplet(x+305,3070,.4,BLUE)
    elif kind=="water": d.polygon([(x+305,2865),(x+245,2950),(x+258,3008),(x+305,3032),(x+352,3008),(x+365,2950)],fill=SKY,outline=BLUE); d.line((x+200,3075,x+410,3075),fill=BLUE,width=12); d.line((x+220,3110,x+390,3110),fill=BLUE,width=8)
    else: tree_icon(x+305,2990,.5)
    center(x+305,3140,title,29,DEEP,True)
    lines=wrap_lines(body,font(23),540)
    for j,line in enumerate(lines[:2]):
        d.text((x+35,3190+j*32),line,font=font(23),fill=INK)

# Actions band
rounded((105,3370,2695,3860),35,(230,239,222),outline=(198,218,193),width=3)
txt(155,3405,"¿QUÉ PODEMOS HACER?",40,DEEP,True)
actions=[
    (160,"Ahorra energía","Apaga lo que no usas; elige equipos eficientes."),
    (800,"Muévete mejor","Camina, usa bici o transporte público cuando sea posible."),
    (1440,"Cuida los bosques","Protege árboles y participa en reforestación nativa."),
    (2080,"Consume con menos residuos","Reutiliza, repara, separa y compra solo lo necesario."),
]
for x,title,body in actions:
    # numbered icon medallion
    d.ellipse((x,3505,x+110,3615),fill=GREEN,outline=WHITE,width=5)
    center(x+55,3530,str(actions.index((x,title,body))+1),48,WHITE,True)
    txt(x+135,3500,title,26,DEEP,True)
    paragraph(x+135,3545,body,420,22,INK,False,30,4)
center(1400,3775,"Proteger el clima también es cuidar el agua, la salud y la vida de todas las personas.",26,DEEP,True)

# Small closing mark, kept inside the printable design
center(1400,3890,"Ciencia • Responsabilidad • Acción colectiva",22,MUTED,False)

img.save(OUT,dpi=(240,240),optimize=True)
img.save(PDF,"PDF",resolution=240.0)
print("PNG:",OUT,os.path.getsize(OUT))
print("PDF:",PDF,os.path.getsize(PDF))
