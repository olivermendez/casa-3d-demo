# Texturas derivadas: porcelanato con junta y telas recoloreadas
from PIL import Image, ImageOps, ImageDraw
import random, os
os.makedirs('assets/x',exist_ok=True); random.seed(3)
L=ImageOps.autocontrast(ImageOps.grayscale(Image.open('assets/t/rough_linen_diff.jpg')),cutoff=1)
for n,a,b in(('beige',(150,138,120),(226,216,200)),('grey',(88,88,86),(150,149,145)),('green',(52,66,54),(98,116,96)),('white',(205,202,196),(246,244,240)),('terra',(130,72,50),(188,116,86))):
    ImageOps.colorize(L,a,b).save(f'assets/x/fab_{n}.jpg',quality=88)
S=1024
n=Image.effect_noise((S//8,S//8),40).resize((S,S),3); n2=Image.effect_noise((S,S),14)
b=Image.blend(n,n2,.5); t=ImageOps.colorize(b,(186,178,166),(222,216,206))
d=ImageDraw.Draw(t)
for i in(0,1):
    d.line([(0,i*512),(S,i*512)],fill=(164,157,146),width=3)
    x=i*512; d.line([(x,i*512),(x,i*512+512)],fill=(164,157,146),width=3)
t.save('assets/x/tile.jpg',quality=90)
from PIL import ImageEnhance as E
def tone(src,dst,sat,br,tint=(1,1,1),size=1024):
    i=Image.open(src).convert('RGB').resize((size,size)); i=E.Brightness(E.Color(i).enhance(sat)).enhance(br)
    Image.merge('RGB',[c.point(lambda v,k=k:min(255,int(v*k))) for c,k in zip(i.split(),tint)]).save(dst,quality=88)
tone('assets/gen/grass.png','assets/x/grass.jpg',.55,.72,(1.02,1,.9)); tone('assets/gen/marble.png','assets/x/marble.jpg',.8,.97)
tone('assets/t/wood_floor_deck_diff.jpg','assets/x/deck.jpg',.42,1.25,(1.04,1,.94))
tone('assets/gen2/art1.png','assets/x/art1.jpg',1,1); tone('assets/gen2/art2.png','assets/x/art2.jpg',1,1)
