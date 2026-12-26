import sys
from PIL import Image
o,c,*f=sys.argv[1:]; c=int(c); im=[Image.open(x).convert('RGB') for x in f]; w,h=im[0].size
S=Image.new('RGB',(w*c,h*-(-len(f)//c)))
for i,x in enumerate(im): S.paste(x.resize((w,h)),(i%c*w,i//c*h))
S.save(o)
