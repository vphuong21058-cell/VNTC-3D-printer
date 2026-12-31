from PIL import Image,ImageDraw,ImageFont
import json
f,b=Image.open('front.png'),Image.open('back.png');W,H=f.size;k=W/72;M=int(5*k)
c=Image.new('RGB',(3*W+4*M,H+3*M),'white');d=ImageDraw.Draw(c);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',56)
for n,(t,im) in enumerate((('Front, with sockets',f),('Bare front',f),('Back',b))):
    X=M+n*(W+M);y=int(1.7*M);d.text((X,M//3),t,fill='black',font=ft);c.paste(im,(X,y))
    if n: continue
    for ref,kind,x,py,(x0,x1,y0,y1) in json.load(open('parts.json')):
        R=lambda a,b_,e,h,col:d.rectangle((X+a*k,y+b_*k,X+e*k,y+h*k),fill=col,outline=(60,60,60),width=3)
        v=kind=='V4';q=int(kind[1]);p=3.5 if v else 2.5
        R(x0,y0,x1,y1,(31,150,84) if v else (236,232,220));R(x0+.8,y0+.8,x1-.8,y1-.8,(20,105,58) if v else (205,200,186))
        for i in range(q):
            z=x+(i-(q-1)/2)*p;R(z-.4,py-.4,z+.4,py+.4,(225,190,90))
c.save('breakout-board.png');print(c.size)
