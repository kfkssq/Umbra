"""Deterministic monochrome UI symbols; project-owned source and generated PNGs."""
from pathlib import Path
from PIL import Image,ImageDraw
import math
out=Path(__file__).resolve().parents[1]/'SourceArt/Rogue';out.mkdir(parents=True,exist_ok=True)
def icon(name,arrows,targets=False):
 scale=4;im=Image.new('RGBA',(256*scale,256*scale),(27,29,33,255));d=ImageDraw.Draw(im)
 def line(points,fill,width):d.line([(int(x*scale),int(y*scale)) for x,y in points],fill=fill,width=int(width*scale),joint='curve')
 if targets:
  for x in [115,165]:d.ellipse(((x-20)*scale,74*scale,(x+20)*scale,182*scale),outline=(130,135,143,255),width=6*scale)
 for x,y,angle,length in arrows:
  c,s=math.cos(angle),math.sin(angle)
  def p(a,b):return (x+c*a-s*b,y+s*a+c*b)
  line([p(0,0),p(length-15,0)],(242,240,225,255),8)
  d.polygon([(int(a*scale),int(b*scale)) for a,b in [p(length,0),p(length-29,-17),p(length-22,0),p(length-29,17)]],fill=(242,240,225,255))
  for a in [8,20]:line([p(a,-13),p(a+13,0),p(a,13)],(242,240,225,255),6)
 im.resize((256,256),Image.Resampling.LANCZOS).save(out/(name+'.png'))
icon('RapidFire',[(29,65,0,190),(48,128,0,171),(29,191,0,190)])
icon('PenetratingShot',[(27,128,0,210)],True)
icon('ArrowRain',[(40,35,1.2,190),(115,25,1.2,180),(190,45,1.2,155)])
