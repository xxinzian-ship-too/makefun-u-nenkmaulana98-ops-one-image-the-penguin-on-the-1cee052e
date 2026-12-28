"""Penguin night shift at a tiny lighthouse, wordless PIL illustration."""
import math, os
from pathlib import Path
from PIL import Image, ImageDraw
CANVAS=1024
def finish(image):
    out=Path(os.environ.get("MAKEFUN_OUTPUT_DIR","/output")); out.mkdir(parents=True,exist_ok=True)
    target=out/"entry.png"
    image.save(target,format="PNG",optimize=True)
    if image.size!=(CANVAS,CANVAS) or target.stat().st_size>1024*1024:
        raise ValueError("bad entry.png")
    print(f"wrote {target} 1024x1024 {target.stat().st_size} bytes")

def render():
    img=Image.new("RGB",(CANVAS,CANVAS),(18,28,64)); d=ImageDraw.Draw(img)
    for x,y in [(90,90),(220,150),(820,80),(930,200),(640,110),(120,300),(900,340)]:
        d.ellipse([x-5,y-5,x+5,y+5],fill=(255,244,190))
    d.ellipse([800,60,940,200],fill=(250,236,180)); d.ellipse([845,45,955,175],fill=(18,28,64))
    # lamp beam
    d.polygon([(430,300),(1024,170),(1024,430)],fill=(255,226,130))
    d.polygon([(430,300),(0,210),(0,420)],fill=(240,205,110))
    # sea + sleepy boats
    d.rectangle([0,740,CANVAS,CANVAS],fill=(24,70,110))
    for y in range(770,1024,42):
        for x in range(0,1024,90): d.arc([x,y,x+60,y+24],0,180,fill=(90,150,190),width=4)
    for cx,cy,s in [(150,830,1),(860,870,0.8)]:
        d.polygon([(cx-80*s,cy),(cx+80*s,cy),(cx+50*s,cy+36*s),(cx-50*s,cy+36*s)],fill=(150,90,50))
        d.line([cx,cy,cx,cy-95*s],fill=(230,220,200),width=6)
        d.polygon([(cx,cy-95*s),(cx,cy-10*s),(cx+58*s,cy-10*s)],fill=(245,240,225))
        d.arc([cx+18*s,cy-70*s,cx+52*s,cy-40*s],20,160,fill=(60,60,80),width=4)  # closed sleepy eye on sail
    # rocky island + tiny lighthouse
    d.polygon([(250,760),(620,760),(560,640),(330,640)],fill=(70,74,92))
    d.polygon([(380,650),(500,650),(478,330),(402,330)],fill=(245,242,235))
    for y0,y1 in [(560,615),(450,505),(345,395)]:
        d.polygon([(388+(650-y0)*0.06,y0),(492-(650-y0)*0.06,y0),(488-(650-y1)*0.06,y1),(392+(650-y1)*0.06,y1)],fill=(205,60,60))
    d.rectangle([398,270,482,335],fill=(50,54,72)); d.ellipse([415,282,465,332],fill=(255,232,140))
    d.polygon([(385,272),(495,272),(440,215)],fill=(160,45,45))
    d.rectangle([425,575,458,650],fill=(90,60,40))
    # penguin keeper with lantern + scarf, waving at boats
    d.ellipse([540,520,690,760],fill=(35,40,58)); d.ellipse([575,575,655,745],fill=(250,250,246))
    d.ellipse([565,455,665,565],fill=(35,40,58)); d.ellipse([585,490,645,550],fill=(250,250,246))
    d.ellipse([598,505,612,520],fill=(20,20,30)); d.ellipse([622,505,636,520],fill=(20,20,30))
    d.polygon([(608,522),(628,522),(618,540)],fill=(245,160,50))
    d.rectangle([560,545,670,578],fill=(205,60,60)); d.rectangle([640,565,675,650],fill=(205,60,60))
    d.polygon([(545,590),(470,660),(505,690),(560,640)],fill=(35,40,58))  # flipper holding lantern
    d.polygon([(685,590),(765,510),(790,540),(700,650)],fill=(35,40,58))  # waving flipper
    d.rectangle([438,648,492,712],fill=(60,50,35)); d.ellipse([450,660,480,700],fill=(255,220,120))
    d.polygon([(565,758),(615,758),(600,782),(550,782)],fill=(245,160,50))
    d.polygon([(625,758),(675,758),(690,782),(640,782)],fill=(245,160,50))
    # mug of cocoa on rock
    d.rectangle([700,700,745,745],fill=(205,60,60)); d.arc([735,708,765,740],-80,80,fill=(205,60,60),width=6)
    return img
if __name__=="__main__": finish(render())
