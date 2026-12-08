#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os
ASSETS="_comic_smart"
OUTDIR="_comic_smart_con_texto"
os.makedirs(OUTDIR, exist_ok=True)
def get_font(size, bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p,size)
    except: return ImageFont.load_default()

comic=[
 ("panel1.png","1. Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited!"),
 ("panel2.png","2. On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning."),
 ("panel3.png","3. Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring."),
 ("panel4.png","4. After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous."),
 ("panel5.png","5. Later, we hurried to finish, but when we fixed one fault, another one appeared. We worked together and we did not give up."),
 ("panel6.png","6. Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy."),
]
for img_name, caption in comic:
    img=Image.open(os.path.join(ASSETS,img_name)).convert("RGB")
    W,H=img.size
    extra=230
    new=Image.new("RGB",(W,H+extra),"white")
    new.paste(img,(0,0))
    d=ImageDraw.Draw(new)
    d.rectangle([0,0,W-1,H-1],outline="black",width=6)
    x0,y0,x1,y1=20,H+15,W-20,H+extra-15
    d.rounded_rectangle([x0,y0,x1,y1],radius=25,fill=(255,242,153),outline="black",width=4)
    font=get_font(36)
    max_w=x1-x0-50
    words=caption.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=max_w: cur=t
        else:
            if cur: lines.append(cur)
            cur=w
    if cur: lines.append(cur)
    line_h=46; total=len(lines)*line_h; y=y0+(y1-y0-total)//2+5
    for ln in lines:
        tw=d.textlength(ln,font=font)
        d.text((x0+(x1-x0-tw)//2,y),ln,fill="black",font=font)
        y+=line_h
    out=os.path.join(OUTDIR,img_name.replace(".png","_texto.png"))
    new.save(out); print(out)
print("listo")
