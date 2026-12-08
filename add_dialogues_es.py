#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os
ASSETS="_comic_smart_con_texto_es"
OUTDIR="_comic_smart_dialogo_es"
os.makedirs(OUTDIR, exist_ok=True)
def get_font(size, bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p,size)
    except: return ImageFont.load_default()

dialogues = {
 "panel1_texto.png":[("¡Hicimos un estacionamiento\ninteligente\npara la escuela!",40,50),("¡Se veía genial!",920,60)],
 "panel2_texto.png":[("¡Primero, intentamos\nterminarlo!",40,50),("¡Trabajamos\nrápido!",930,60)],
 "panel3_texto.png":[("¡Entonces, la pantalla\nno encendió!",40,50),("¡Vi un cable\nen mal estado!",900,50)],
 "panel4_texto.png":[("Después de eso,\nel maestro vino\ny nos dijo:\n¡apúrense!",40,40),("¡Estábamos\ntrabajando duro,\nmaestro!",880,50)],
 "panel5_texto.png":[("¡Arreglamos un error,\npero apareció otro!",40,50),("¡No nos\nrendimos!",930,50)],
 "panel6_texto.png":[("¡Finalmente, lo\nterminamos a tiempo!",40,50),("¡Funcionó!\n¡Nos sentimos\nmuy orgullosos!",900,50)],
}
def draw_bubble(draw,x,y,text,font):
    lines=text.split("\n")
    max_w=max(draw.textlength(ln,font=font) for ln in lines)
    line_h=font.size+8
    h=len(lines)*line_h+30; w=max_w+40
    draw.rounded_rectangle([x,y,x+w,y+h],radius=25,fill="white",outline="black",width=4)
    tx=x+w//2; ty=y+h
    draw.polygon([(tx-15,ty-2),(tx+15,ty-2),(tx,ty+35)],fill="white",outline="black")
    draw.line([(tx-15,ty-2),(tx+15,ty-2)],fill="white",width=4)
    ty2=y+15
    for ln in lines:
        tw=draw.textlength(ln,font=font)
        draw.text((x+(w-tw)//2,ty2),ln,fill="black",font=font); ty2+=line_h
for img_name,bubbles in dialogues.items():
    img=Image.open(os.path.join(ASSETS,img_name)).convert("RGB")
    d=ImageDraw.Draw(img); font=get_font(34,bold=True)
    for text,x,y in bubbles: draw_bubble(d,x,y,text,font)
    out=os.path.join(OUTDIR,img_name.replace("_texto.png","_dialogo.png"))
    img.save(out); print(out)
print("listo dialogos ES")
