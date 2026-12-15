"""Make a synthetic scanned plan set for testing PlanSlice.

Usage: python3 tools/make-sample.py OUT.pdf PAGES [WIDTH_PX]
Draws fake rooms, dimensions and notes on 36 x 24 in sheets, adds scanner
noise and embeds each sheet as a JPEG, like a real scanned plan set with no
text layer. The default 7200 px width (200 dpi) makes about 10 MB per page.
Needs Pillow and reportlab.
"""
import random, io, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
random.seed(1)
W,H=int(sys.argv[3]) if len(sys.argv)>3 else 7200, (int(sys.argv[3])*2//3 if len(sys.argv)>3 else 4800)  # 36x24 in sheet; default 200 dpi
out=sys.argv[1]; n=int(sys.argv[2])
c=canvas.Canvas(out,pagesize=(36*72,24*72))
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22); fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',60)
except Exception: f=fb=ImageFont.load_default()
for p in range(n):
    im=Image.new('L',(W,H),245); d=ImageDraw.Draw(im)
    d.rectangle([60,60,W-60,H-60],outline=0,width=8)
    for k in range(40):
        x=random.randint(300,5500); y=random.randint(300,3800); w=random.randint(500,1400); h=random.randint(400,1000)
        d.rectangle([x,y,x+w,y+h],outline=20,width=10)
        d.text((x+40,y+40),f"ROOM {k+1}  {w//40}'-{random.randint(0,11)}\" x {h//40}'-{random.randint(0,11)}\"",fill=0,font=f)
        d.line([x,y-60,x+w,y-60],fill=40,width=3); d.text((x+w//2-60,y-95),f"{w//40}'-{random.randint(0,11)}\"",fill=0,font=f)
    d.text((6200,4500),f"A-{101+p}",fill=0,font=fb)
    for y in range(200,4600,26): d.text((6400,y),"NOTE: verify all dims in field",fill=60,font=f) if y<1600 else None
    # scanner noise to make it heavy like a real scan
    noise=Image.effect_noise((W,H),28)
    im=Image.blend(im,noise,0.18)
    b=io.BytesIO(); im.save(b,'JPEG',quality=92); b.seek(0)
    c.drawImage(ImageReader(b),0,0,36*72,24*72); c.showPage()
    print('page',p+1,len(b.getvalue())//1024,'KB',flush=True)
c.save()
