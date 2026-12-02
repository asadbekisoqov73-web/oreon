from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
def money(n): return f"{n:,}".replace(",", " ") + " UZS"
def ensure_assets():
    base = ROOT / "assets"
    (base / "products").mkdir(parents=True, exist_ok=True)
    (base / "banners").mkdir(parents=True, exist_ok=True)
    palette = {"original":(21,101,255),"chocolate":(123,75,47),"strawberry":(232,76,125),"vanilla":(218,190,115),"double":(85,145,255),"cakesters":(150,90,55),"mini":(60,160,190),"thins":(160,180,205)}
    for name, color in palette.items():
        path = base / "products" / f"{name}.png"
        if path.exists(): continue
        im = Image.new("RGB", (700,700), (11,15,20)); d = ImageDraw.Draw(im)
        for y in range(700): d.line((0,y,700,y), fill=(13,45+int(26*(1-y/700)),100+int(61*(1-y/700))))
        d.rounded_rectangle((90,75,610,620), radius=38, fill=(17,25,38), outline=color, width=5)
        d.ellipse((220,165,480,425), fill=(20,22,25), outline=(220,230,240), width=7); d.ellipse((255,200,445,390), fill=color); d.ellipse((285,230,415,360), fill=(245,247,250))
        try: f=ImageFont.truetype("DejaVuSans-Bold.ttf",50); s=ImageFont.truetype("DejaVuSans.ttf",23)
        except OSError: f=s=ImageFont.load_default()
        for text, y, font in [("OREON",460,f),(name.upper(),535,s)]:
            box=d.textbbox((0,0),text,font=font); d.text(((700-(box[2]-box[0]))/2,y),text,font=font,fill="white")
        im.save(path)
    for file,title in [("logo.png","OREON"),("welcome.png","TIMELESS TASTE. MODERN TWIST."),("offer.png","BLUE HOUR · DEMO OFFER"),("about.png","A MODERN COOKIE MOMENT")]:
        path=base/file
        if path.exists(): continue
        im=Image.new("RGB",(1200,600),(11,15,20)); d=ImageDraw.Draw(im)
        for x in range(1200): d.line((x,0,x,600),fill=(13+int(x*8/1200),35+int(x*45/1200),76+int(x*100/1200)))
        try: font=ImageFont.truetype("DejaVuSans-Bold.ttf",76)
        except OSError: font=ImageFont.load_default()
        d.rounded_rectangle((45,45,1155,555),radius=32,outline=(130,175,255),width=3); d.text((70,245),title,font=font,fill="white"); im.save(path)
