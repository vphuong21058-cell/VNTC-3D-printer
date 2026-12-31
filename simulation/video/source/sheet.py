import sys
from PIL import Image
n=sys.argv[1].split(',');c=int(sys.argv[2]) if len(sys.argv)>2 else 3;w=1920//c;h=w*9//16
W=Image.new('RGB',(c*w,((len(n)+c-1)//c)*h))
for i,x in enumerate(n): W.paste(Image.open(f'/home/user/film/shots/{x}.jpg').resize((w,h)),(i%c*w,i//c*h))
W.save('/home/user/film/sheet.jpg',quality=88)
