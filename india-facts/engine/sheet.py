import sys,glob
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.jpg'));w,h,c=360,640,7
o=Image.new('RGB',(w*min(c,len(f)),h*((len(f)-1)//c+1)))
for i,p in enumerate(f):o.paste(Image.open(p).resize((w,h)),((i%c)*w,(i//c)*h))
o.save(sys.argv[2],quality=88)
