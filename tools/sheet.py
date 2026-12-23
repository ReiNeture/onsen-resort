"""python tools/sheet.py out.jpg 欄數 寬 圖1 圖2 ..."""
import sys; from PIL import Image,ImageDraw; import os
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]; ims=[Image.open(f).convert('RGB') for f in fs]; ims=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in ims]; h=max(i.height for i in ims); r=(len(ims)+c-1)//c; S=Image.new('RGB',(c*w,r*h)); d=ImageDraw.Draw(S)
for k,i in enumerate(ims): S.paste(i,((k%c)*w,(k//c)*h)); d.text(((k%c)*w+6,(k//c)*h+4),os.path.splitext(os.path.basename(fs[k]))[0],fill='yellow')
S.save(o,quality=88)
