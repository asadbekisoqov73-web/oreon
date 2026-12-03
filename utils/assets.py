"""Create original cookie-themed demo artwork locally with Pillow.
Art is illustrative and does not reproduce official packaging or logos.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path("assets")
BLUE = (31, 92, 178)

def font(size):
    for name in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try: return ImageFont.truetype(name, size)
        except OSError: pass
    return ImageFont.load_default()

def make_art(path: Path, title: str, subtitle: str, accent: tuple, product: bool=False):
    w,h=1000,650
    im=Image.new("RGB",(w,h),(5,15,43)); px=im.load()
    for y in range(h):
        for x in range(w):
            glow=max(0,1-(((x-760)/700)**2+((y-310)/560)**2)**.5)
            px[x,y]=(int(5+accent[0]*glow*.52),int(15+accent[1]*glow*.52),int(43+accent[2]*glow*.52))
    d=ImageDraw.Draw(im,"RGBA")
    for r in range(260,30,-25): d.ellipse((730-r,325-r,730+r,325+r),outline=(*accent,32),width=2)
    if product:
        d.rounded_rectangle((600,105,850,535),radius=36,fill=(9,35,91,255),outline=(255,255,255,230),width=4)
        d.rounded_rectangle((617,122,833,518),radius=28,fill=(12,51,122,255),outline=(*accent,255),width=3)
        # Original illustrative cookie medallion and package typography.
        d.ellipse((654,175,796,317),fill=(34,25,22,255),outline=(205,174,137,255),width=5)
        d.ellipse((682,203,768,289),fill=(242,235,219,255))
        for x,y in ((672,194),(757,193),(671,270),(756,270),(714,183),(714,291)):
            d.ellipse((x,y,x+10,y+10),fill=(8,14,30,255))
        d.text((645,350),"OREO",font=font(37),fill=(255,255,255,255),stroke_width=1,stroke_fill=(25,66,145,255))
        d.text((650,402),title[:18],font=font(17),fill=(210,228,255,255))
    d.text((64,58),"OREO · DEMO",font=font(29),fill=(255,255,255,255))
    d.line((64,110,220,110),fill=(*accent,255),width=4)
    d.text((64,225),title,font=font(46),fill=(255,255,255,255))
    d.text((64,295),subtitle,font=font(23),fill=(208,222,247,255))
    d.text((64,562),"INDEPENDENT DEMO · NOT AN OFFICIAL BRAND STORE",font=font(15),fill=(164,198,255,255))
    im.save(path,quality=91)

def ensure_assets():
    OUT.mkdir(exist_ok=True)
    colors=[(57,133,255),(98,175,255),(255,196,94),(133,177,255),(92,155,235),(102,132,255),(255,137,172)]
    names=["Original","Double Creme","Golden","Mini","Thins","Chocolate Creme","Birthday Cake"]
    keys=["original","double_creme","golden","mini","thins","chocolate","birthday_cake"]
    for key,name,clr in zip(keys,names,colors): make_art(OUT/f"{key}.jpg",name,"Cookie & creme demo selection",clr,True)
    promos=[("CLASSIC PAIR","A little treat for two",(55,125,255)),("CREME MOMENT","Double the indulgence",(100,155,255)),("GOLDEN DAYS","Brighten your everyday",(240,185,75)),("MINI JOY","Small cookies, big smiles",(75,170,235)),("WEEKEND BOX","Pick your favourite mix",(100,125,255)),("BIRTHDAY EDITION","Make a moment sweeter",(235,110,155))]
    for i,(title,sub,clr) in enumerate(promos,1): make_art(OUT/f"promo{i}.jpg",title,sub,clr)
    make_art(OUT/"welcome.jpg","COOKIE & CREME","A classic, reimagined",BLUE)
    make_art(OUT/"about.jpg","A LITTLE JOY","An independent cookie demo",(81,145,235))
