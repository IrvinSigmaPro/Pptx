#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os
ASSETS="_comic_smart"
OUTDIR="_comic_smart_con_texto_es"
os.makedirs(OUTDIR, exist_ok=True)
def get_font(size, bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p,size)
    except: return ImageFont.load_default()

comic=[
 ("panel1.png","1. Hace dos semanas tuvimos la muestra educativa. Mis amigos y yo hicimos un estacionamiento inteligente para el proyecto del maestro Olazaran. ¡Estábamos muy emocionados!"),
 ("panel2.png","2. El día de la muestra, nuestro proyecto todavía no estaba terminado. Primero, intentamos terminarlo por la mañana."),
 ("panel3.png","3. Entonces, de pronto, vimos un problema. La pantalla no encendía. Revisamos los cables y vimos un error en la conexión del cableado."),
 ("panel4.png","4. Después de eso, el maestro vino y nos dijo que nos apuráramos. La muestra empezaba a la 1 p.m. Nos sentíamos muy nerviosos."),
 ("panel5.png","5. Más tarde, nos apuramos para terminar, pero cuando arreglábamos un fallo, aparecía otro. Trabajamos juntos y no nos rendimos."),
 ("panel6.png","6. Finalmente, diez minutos antes de la muestra, terminamos el proyecto y lo presentamos. ¡Funcionó muy bien! Nos sentimos orgullosos y felices."),
]
for img_name, caption in comic:
    img=Image.open(os.path.join(ASSETS,img_name)).convert("RGB")
    W,H=img.size
    extra=250
    new=Image.new("RGB",(W,H+extra),"white")
    new.paste(img,(0,0))
    d=ImageDraw.Draw(new)
    d.rectangle([0,0,W-1,H-1],outline="black",width=6)
    x0,y0,x1,y1=20,H+15,W-20,H+extra-15
    d.rounded_rectangle([x0,y0,x1,y1],radius=25,fill=(255,242,153),outline="black",width=4)
    font=get_font(34)
    max_w=x1-x0-50
    words=caption.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=max_w: cur=t
        else:
            if cur: lines.append(cur)
            cur=w
    if cur: lines.append(cur)
    line_h=44; total=len(lines)*line_h; y=y0+(y1-y0-total)//2+5
    for ln in lines:
        tw=d.textlength(ln,font=font)
        d.text((x0+(x1-x0-tw)//2,y),ln,fill="black",font=font)
        y+=line_h
    out=os.path.join(OUTDIR,img_name.replace(".png","_texto.png"))
    new.save(out); print(out)
print("listo ES")
