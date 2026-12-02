"""Create original premium-style OREON graphics locally using Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = Path("assets")
BLUE = (31, 116, 255)

def font(size):
    for name in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try: return ImageFont.truetype(name, size)
        except OSError: pass
    return ImageFont.load_default()

def make_art(path: Path, title: str, subtitle: str, accent: tuple, product: bool=False):
    w,h=1000,650
    im=Image.new("RGB",(w,h),(8,11,20)); px=im.load()
    for y in range(h):
        for x in range(w):
            glow=max(0,1-(((x-760)/700)**2+((y-300)/540)**2)**.5)
            px[x,y]=(int(8+accent[0]*glow*.42),int(11+accent[1]*glow*.42),int(20+accent[2]*glow*.42))
    d=ImageDraw.Draw(im,"RGBA")
    for r in range(260,30,-25): d.ellipse((730-r,325-r,730+r,325+r),outline=(*accent,28),width=2)
    if product:
        d.rounded_rectangle((590,120,840,530),radius=36,fill=(16,20,34,255),outline=(*accent,255),width=4)
        d.rounded_rectangle((610,145,820,505),radius=28,fill=(10,13,23,255),outline=(255,255,255,45),width=2)
        d.text((650,235),"OREON",font=font(34),fill=(255,255,255,255))
        d.text((664,287),"CREME",font=font(20),fill=(*accent,255))
        for i in range(3):
            x=665+i*55; d.ellipse((x,355,x+42,397),fill=(31,28,34,255),outline=(160,160,180,255),width=2); d.ellipse((x+9,367,x+33,385),fill=(235,235,244,255))
    d.text((64,58),"OREON®",font=font(32),fill=(255,255,255,255))
    d.line((64,112,210,112),fill=(*accent,255),width=4)
    d.text((64,230),title,font=font(48),fill=(255,255,255,255))
    d.text((64,300),subtitle,font=font(24),fill=(190,200,220,255))
    d.text((64,555),"TIMELESS TASTE. MODERN TWIST.",font=font(18),fill=(*accent,255))
    im.save(path,quality=92)

def ensure_assets():
    OUT.mkdir(exist_ok=True)
    colors=[(40,130,255),(140,70,255),(255,70,140),(255,180,60),(50,210,190),(240,80,70),(90,145,255),(120,110,255)]
    names=["Original","Chocolate","Strawberry","Vanilla","Double Creme","Cakesters","Mini","Thins"]
    for key,name,clr in zip(("original","chocolate","strawberry","vanilla","double_creme","cakesters","mini","thins"),names,colors): make_art(OUT/f"{key}.jpg",name,"A signature cookie experience",clr,True)
    promos=[("MIDNIGHT DROP","A little wonder after dark",(35,110,255)),("DOUBLE THE CREME","Two packs, one perfect moment",(150,80,255)),("BERRY SEASON","Bright notes. Beautiful days.",(255,70,140)),("THE OREON EDIT","Your favorites, together",(55,185,220)),("GIFT THE MOMENT","A premium box made to share",(230,160,55)),("WEEKEND RITUAL","Make every pause memorable",(100,130,255))]
    for i,(title,sub,clr) in enumerate(promos,1): make_art(OUT/f"promo{i}.jpg",title,sub,clr)
    make_art(OUT/"welcome.jpg","TIMELESS TASTE","MODERN TWIST",BLUE)
    make_art(OUT/"about.jpg","A NEW CLASSIC","Made for little moments",(70,135,255))
