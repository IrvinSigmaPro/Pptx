from PIL import Image, ImageDraw, ImageFont
import os, math, random
ROOT=os.path.dirname(os.path.abspath(__file__))
W,H=2800,3960
PNG=os.path.join(ROOT,"Diseno_Periodico_Mural_Calentamiento_Global_Papel.png")
PDF=os.path.join(ROOT,"Diseno_Periodico_Mural_Calentamiento_Global_Papel.pdf")
FD="/usr/share/fonts/truetype/dejavu/"
BG=(20,21,25); BLACK=(15,16,19); RED=(177,55,58); RED2=(205,81,81); BLUE=(38,93,163); SKY=(130,184,226); PALE=(248,247,241); GRAY=(212,212,207); WHITE=(255,255,255); INK=(32,34,38); GREEN=(73,126,79); GOLD=(239,190,68); BLUEPALE=(220,234,248); DEEP=(31,73,112)
img=Image.new("RGB",(W,H),(195,193,185)); d=ImageDraw.Draw(img)
def f(n,b=False): return ImageFont.truetype(FD+("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"),n)
def rr(box,r,fill,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def text(x,y,s,n,color=INK,b=False): d.text((x,y),s,font=f(n,b),fill=color)
def center(cx,y,s,n,color=INK,b=False,stroke=0,stroke_fill=None): d.text((cx,y),s,font=f(n,b),fill=color,anchor="mt",stroke_width=stroke,stroke_fill=stroke_fill)
def wrap(s,ft,mw):
    words=s.split(); out=[]; line=""
    for word in words:
        trial=(line+" "+word).strip()
        if d.textlength(trial,font=ft)<=mw or not line: line=trial
        else: out.append(line); line=word
    if line: out.append(line)
    return out
def para(x,y,s,mw,n=28,color=INK,b=False,leading=None,maxlines=None):
    ft=f(n,b); lines=wrap(s,ft,mw); leading=leading or int(n*1.42)
    if maxlines: lines=lines[:maxlines]
    for i,line in enumerate(lines): d.text((x,y+i*leading),line,font=ft,fill=color)
    return y+len(lines)*leading
def star(cx,cy,r,fill,outline=WHITE):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr0=r if i%2==0 else r*.46
        pts.append((cx+math.cos(a)*rr0,cy+math.sin(a)*rr0))
    d.polygon(pts,fill=fill,outline=outline)
def double_star(cx,cy,r):
    star(cx,cy,r,RED,(225,225,220)); star(cx-5,cy-5,r*.68,(220,218,210),(255,255,255))
def paper_card(x,y,w,h,title,accent=RED,tilt=0,body=None):
    # rectangular clipped-paper style with a visible shadow, textured paper and tape
    rr((x+10,y+14,x+w+10,y+h+14),10,(5,6,8))
    rr((x,y,x+w,y+h),8,PALE,(193,191,182),3)
    random.seed(x+y)
    for _ in range(int(w*h/28000)):
        px=random.randint(x+10,x+w-10); py=random.randint(y+10,y+h-10)
        d.point((px,py),fill=random.choice([(238,237,230),(242,241,234),(232,231,223)]))
    d.rectangle((x,y,x+w,y+78),fill=accent)
    d.text((x+28,y+16),title,font=f(31,True),fill=WHITE)
    # two strips of translucent-looking tape
    d.polygon([(x+w*.36,y-16),(x+w*.60,y-12),(x+w*.58,y+25),(x+w*.34,y+22)],fill=(154,191,215),outline=WHITE)
    if body: para(x+32,y+112,body,w-64,28,INK,False,40)
def draw_sun(cx,cy,r):
    for a in range(0,360,45):
        an=math.radians(a); d.line((cx+math.cos(an)*r*1.2,cy+math.sin(an)*r*1.2,cx+math.cos(an)*r*1.55,cy+math.sin(an)*r*1.55),fill=GOLD,width=10)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=GOLD,outline=RED,width=6)
def earth(cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(62,154,194),outline=WHITE,width=8)
    d.polygon([(cx-r*.7,cy-r*.45),(cx-r*.45,cy-r*.72),(cx-r*.2,cy-r*.55),(cx-r*.27,cy-r*.2),(cx-r*.02,cy-r*.08),(cx-r*.22,cy+r*.1),(cx-r*.4,cy+r*.58),(cx-r*.62,cy+r*.35)],fill=(86,148,87))
    d.polygon([(cx+r*.05,cy-r*.58),(cx+r*.4,cy-r*.48),(cx+r*.7,cy-r*.2),(cx+r*.53,cy),(cx+r*.74,cy+r*.22),(cx+r*.47,cy+r*.43),(cx+r*.24,cy+r*.34),(cx+r*.05,cy+r*.62),(cx-r*.06,cy+r*.3),(cx+r*.09,cy+r*.06)],fill=(111,164,91))
    d.ellipse((cx-r-35,cy-r-35,cx+r+35,cy+r+35),outline=SKY,width=10)
def arrow(x1,y1,x2,y2,color=GOLD,w=12):
    d.line((x1,y1,x2,y2),fill=color,width=w)
    a=math.atan2(y2-y1,x2-x1); r=25
    d.polygon([(x2,y2),(x2-r*math.cos(a-.55),y2-r*math.sin(a-.55)),(x2-r*math.cos(a+.55),y2-r*math.sin(a+.55))],fill=color)
def icon(kind,cx,cy,s=1):
    if kind=="factory":
        x=cx-90*s; y=cy-45*s
        d.rectangle((x,y+32*s,x+180*s,y+130*s),fill=(220,221,214),outline=BLUE,width=5)
        d.polygon([(x,y+32*s),(x+46*s,y-2*s),(x+46*s,y+32*s),(x+95*s,y-8*s),(x+95*s,y+32*s)],fill=(220,221,214),outline=BLUE)
        d.rectangle((x+128*s,y-90*s,x+157*s,y+34*s),fill=(184,187,181),outline=BLUE,width=4)
        for dx in [25,75,120]: d.rectangle((x+dx*s,y+65*s,x+(dx+21)*s,y+90*s),fill=GOLD)
        for dx,dy in [(-4,-130),(28,-155),(52,-125)]: d.ellipse((x+dx*s,cy+dy*s,x+(dx+36)*s,cy+(dy+29)*s),fill=(185,192,190))
    elif kind=="tree":
        d.rectangle((cx-12*s,cy+15*s,cx+12*s,cy+94*s),fill=(118,83,52))
        for ox,oy,r in [(-42,0,49),(38,-12,53),(0,-55,60)]: d.ellipse((cx+(ox-r)*s,cy+(oy-r)*s,cx+(ox+r)*s,cy+(oy+r)*s),fill=(103,151,86),outline=GREEN,width=4)
    elif kind=="cow":
        d.rounded_rectangle((cx-85*s,cy-35*s,cx+55*s,cy+34*s),radius=15,fill=WHITE,outline=INK,width=5)
        d.ellipse((cx+35*s,cy-48*s,cx+94*s,cy+10*s),fill=WHITE,outline=INK,width=5)
        for dx in [-55,20]: d.line((cx+dx*s,cy+30*s,cx+dx*s,cy+80*s),fill=INK,width=6)
    elif kind=="drop":
        d.polygon([(cx,cy-95*s),(cx-65*s,cy+5*s),(cx-45*s,cy+70*s),(cx,cy+98*s),(cx+45*s,cy+70*s),(cx+65*s,cy+5*s)],fill=SKY,outline=BLUE)
    elif kind=="thermo":
        d.rounded_rectangle((cx-18*s,cy-70*s,cx+18*s,cy+48*s),radius=14,fill=WHITE,outline=RED,width=5)
        d.ellipse((cx-42*s,cy+25*s,cx+42*s,cy+108*s),fill=RED2,outline=RED,width=5)
        d.rectangle((cx-7*s,cy-12*s,cx+7*s,cy+54*s),fill=RED2)

# Wall, black backing and chalkboard texture
rr((35,35,W-35,H-35),30,(174,172,164))
d.rounded_rectangle((70,70,W-70,H-70),radius=24,fill=BG,outline=(93,94,96),width=14)
random.seed(44)
for _ in range(18000):
    x=random.randint(82,W-82); y=random.randint(82,H-82)
    if random.random()<.55: d.point((x,y),fill=random.choice([(23,24,28),(31,32,36),(37,37,41)]))
# Red/silver paper-star border like the handmade reference boards
for y in range(300,3700,310):
    double_star(120,y,62); double_star(W-120,y+35,62)
for x in range(340,2600,330):
    double_star(x,105,48); double_star(x+80,H-105,48)

# Headline, cut-paper / marker look
center(W//2,130,"PERIÓDICO MURAL • DETERIORO AMBIENTAL GLOBAL",31,(207,215,220),True)
center(W//2,180,"CALENTAMIENTO GLOBAL",105,RED,True,5,(220,220,218))
center(W//2,310,"EFECTO INVERNADERO Y CAMBIO CLIMÁTICO",40,WHITE,True)
# thin imperfect chalk underline
d.line((290,390,2510,397),fill=RED,width=8)
d.line((330,405,2470,410),fill=(220,220,214),width=3)

# Top information: clippings at the sides, drawn Earth in the middle
paper_card(145,475,725,910,"¿QUÉ ESTÁ PASANDO?",BLUE)
text(185,590,"Calentamiento global",30,BLUE,True)
para(185,640,"Es el aumento sostenido de la temperatura media de la Tierra.",645,28,INK,False,40)
text(185,845,"Cambio climático",30,BLUE,True)
para(185,895,"Son cambios duraderos en temperatura, lluvias, vientos y océanos. El calentamiento actual es uno de sus principales impulsores.",645,28,INK,False,40)
rr((180,1200,835,1325),14,BLUEPALE,outline=(164,190,209),width=2)
text(208,1218,"En pocas palabras:",24,BLUE,True)
para(208,1253,"más calor cambia el equilibrio del clima.",590,23,INK,False,29,2)

# Center paper diagram
paper_card(1010,475,780,910,"¿CÓMO ATRAPA CALOR?",RED)
draw_sun(1125,760,58); earth(1400,890,225)
arrow(1175,815,1245,840,GOLD,11); arrow(1400,640,1400,570,RED2,11); arrow(1480,665,1545,600,RED2,10); arrow(1595,735,1550,790,RED,10)
for cx,cy,label in [(1175,1010,"CO₂"),(1625,970,"CH₄"),(1190,1120,"N₂O")]:
    d.ellipse((cx-45,cy-30,cx+45,cy+30),fill=WHITE,outline=GREEN,width=4); center(cx,cy-17,label,21,INK,True)
center(1400,1185,"La luz solar entra; la superficie",23,INK,True)
center(1400,1218,"devuelve calor y algunos gases",23,INK,True)
center(1400,1251,"retienen una parte en la atmósfera.",23,INK,True)

paper_card(1930,475,725,910,"EFECTO INVERNADERO",GREEN)
text(1970,590,"Natural",30,GREEN,True)
para(1970,640,"Es necesario para conservar una temperatura habitable: parte del calor queda cerca de la Tierra.",645,28,INK,False,40)
text(1970,895,"Intensificado",30,RED,True)
para(1970,945,"Al aumentar CO₂, metano (CH₄) y óxido nitroso (N₂O), se retiene más calor del necesario.",645,28,INK,False,40)
rr((1965,1200,2620,1325),14,(246,228,220),outline=(225,195,181),width=2)
para(1990,1220,"La causa principal hoy es la actividad humana.",600,23,RED,True,29,2)

# Chain strip
rr((145,1455,2655,1695),14,(29,74,119),outline=(200,205,206),width=4)
center(1400,1480,"LA RELACIÓN",25,(205,220,231),True)
center(1400,1524,"Más gases  →  más calor atrapado  →  calentamiento  →  cambio climático",38,WHITE,True)
center(1400,1604,"El efecto natural ayuda a la vida; el exceso de GEI altera el equilibrio.",25,(225,229,228),False)

# Causes row, three taped clippings with a second note inside each
center(1400,1720,"CAUSAS PRINCIPALES",38,WHITE,True)
causes=[
    (145,"COMBUSTIBLES FÓSILES","Carbón, petróleo y gas para electricidad y transporte liberan CO₂.","factory",BLUE,"Ahorro de energía y transporte público reducen emisiones."),
    (1010,"DEFORESTACIÓN","Talar o quemar libera carbono y deja menos árboles para absorberlo.","tree",GREEN,"Proteger y restaurar bosques ayuda a capturar carbono."),
    (1875,"AGRICULTURA E INDUSTRIA","Ganadería, fertilizantes, fábricas y residuos emiten GEI.","cow",RED,"Producir con menos desperdicio también reduce emisiones."),
]
for x,title,body,kind,accent,tip in causes:
    paper_card(x,1790,780,650,title,accent)
    icon(kind,x+150,2030,.8)
    para(x+280,1935,body,455,27,INK,False,38,4)
    rr((x+35,2255,x+745,2385),12,BLUEPALE,outline=(176,198,212),width=2)
    text(x+58,2273,"¿QUÉ PODEMOS HACER?",22,BLUE,True)
    para(x+58,2310,tip,665,22,INK,False,30,2)

# Effects row with white cut-out cards
center(1400,2490,"CONSECUENCIAS EN EL PLANETA",38,WHITE,True)
effects=[
    (145,"OLAS DE CALOR","Más días muy calurosos y sequías en algunas regiones.","thermo",RED),
    (780,"LLUVIAS FUERTES","Más riesgo de inundaciones y deslaves.","drop",BLUE),
    (1415,"HIELO Y OCÉANOS","Retroceden glaciares y sube el nivel del mar.","drop",GREEN),
    (2050,"NATURALEZA","Ecosistemas, cultivos y comunidades bajo presión.","tree",RED),
]
for x,title,body,kind,accent in effects:
    paper_card(x,2565,605,540,title,accent)
    icon(kind,x+302,2740,.58)
    para(x+38,2850,body,530,24,INK,False,33,3)

# Action panel, like a large pasted article
paper_card(145,3225,2510,550,"ACCIONES PARA CUIDAR EL CLIMA",BLUE)
acts=[("1","Ahorra energía","Apaga lo que no usas; elige equipos eficientes."),("2","Muévete mejor","Camina, usa bici o transporte público."),("3","Cuida los bosques","Protege y restaura árboles nativos."),("4","Reduce residuos","Reutiliza, repara y compra solo lo necesario.")]
for i,(num,title,body) in enumerate(acts):
    x=200+i*610
    d.ellipse((x,3385,x+92,3477),fill=RED if i%2==0 else BLUE,outline=WHITE,width=4)
    center(x+46,3395,num,54,WHITE,True)
    text(x+115,3385,title,26,DEEP if i%2 else RED,True)
    para(x+115,3428,body,430,22,INK,False,31,3)
center(1400,3625,"Cuidar el clima es cuidar el agua, la salud y la vida.",28,DEEP,True)
# bottom handmade star detail, no additional explanatory text below the design
for x in [490,850,1200,1560,1910,2290]: star(x,3850,30,RED,(230,230,225))

img.save(PNG,dpi=(240,240),optimize=True)
img.save(PDF,"PDF",resolution=240)
print("PNG",PNG,os.path.getsize(PNG)); print("PDF",PDF,os.path.getsize(PDF))
