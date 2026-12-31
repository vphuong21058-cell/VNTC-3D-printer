from PIL import Image,ImageDraw,ImageFont
import json
f,b=Image.open('front.png'),Image.open('back.png');W=f.width;k=W/100;g=f.copy();M=int(10*k)
c=Image.new('RGB',(W+2*M,int(3*W+34*k)),'white');d=ImageDraw.Draw(c);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',60)
y=20;d.text((M,y),'Front, with connectors and tool plugs',fill='black',font=ft);y+=int(15*k)
c.paste(g,(M,y))
for ref,kind,x,py,(x0,x1,y0,y1) in json.load(open('parts.json')):
    R=lambda a,b_,e,h,col,o=(60,60,60):d.rectangle((M+a*k,y+b_*k,M+e*k,y+h*k),fill=col,outline=o,width=3)
    n={'RA4':4,'V2':2}.get(kind,int(kind[1]) if kind[0]=='X' else 0)
    if kind=='RA4':
        R(x0,0,x1,y1,(31,150,84));R(x0+.1,-9.05,x1-.1,0,(40,170,98))
        for i in range(4):
            q=x-5.25+3.5*i;d.ellipse((M+(q-1.2)*k,y-5.2*k,M+(q+1.2)*k,y-2.8*k),fill=(190,193,196));d.line((M+(q-.8)*k,y-4*k,M+(q+.8)*k,y-4*k),fill=(80,80,80),width=5)
            d.rectangle((M+(q-.5)*k,y-12*k,M+(q+.5)*k,y-9.05*k),fill=[(70,110,200),(200,50,45)][i in(1,2)])
    else:
        R(x0,y0,x1,y1,(31,150,84) if kind=='V2' else (236,232,220))
        p=3.5 if kind=='V2' else 2.5;R(x0+.8,y0+.8,x1-.8,y1-.8,(20,105,58) if kind=='V2' else (205,200,186))
        for i in range(n):
            q=x+(i-(n-1)/2)*p;R(q-.4,py-.4,q+.4,py+.4,(225,190,90))
y+=W+int(2*k);d.text((M,y),'Bare front',fill='black',font=ft);y+=int(5*k);c.paste(f,(M,y));y+=W+int(2*k);d.text((M,y),'Back',fill='black',font=ft);y+=int(5*k);c.paste(b,(M,y));y+=W+int(2*k)
c=c.crop((0,0,c.width,y));c.resize((c.width*6//10,c.height*6//10),Image.LANCZOS).save('breakout-board.png')
