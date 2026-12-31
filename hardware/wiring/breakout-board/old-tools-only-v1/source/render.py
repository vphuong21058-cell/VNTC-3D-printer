from PIL import Image,ImageDraw,ImageFont,ImageChops
import numpy as np
from scipy import ndimage
o=lambda f:np.asarray(Image.open(f+'.png').convert('L'))>110
edge=o('Edge_Cuts')
out=~ndimage.binary_fill_holes(edge)
drill=ndimage.binary_dilation(o('dr')&~edge,iterations=0) if 0 else (o('dr')&~edge)
def side(s):
    im=np.zeros(edge.shape+(3,),np.uint8);im[:]=(20,24,28)
    im[o(s+'_Cu')&~edge]=(38,45,52)
    im[o(s+'_SilkS')&~edge]=(241,244,246)
    im[o(s+'_Mask')&~edge]=(200,203,206)
    im[drill]=(255,255,255);im[out]=(255,255,255)
    r=Image.fromarray(im);return r.transpose(Image.FLIP_LEFT_RIGHT) if s=='B' else r
f,b=side('F'),side('B')
W,H=f.size;k=W/100;pad=int(20*k);M=int(4*k)
font=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
c=Image.new('RGB',(W+2*M,3*H+4*pad+100),'white');d=ImageDraw.Draw(c);y=20
def cap(t):
    global y;d.text((M,y),t,fill=(21,25,29),font=font(54));y+=90
cap('Front, with the plugs in');y+=int(14*k);c.paste(f,(M,y))
G,D=(31,150,84),(16,96,54)
wire={0:(70,110,200),1:(200,50,45),2:(200,50,45),3:(70,110,200)}
for i in range(6):
    cx=M+W/2+(i-2.5)*15.6*k
    for t in(1,-1):
        Y=lambda v:y+H/2-t*v*k
        def box(x0,x1,a,e,col):
            p=sorted((Y(a),Y(e)));d.rectangle((cx+x0*k,p[0],cx+x1*k,p[1]),fill=col,outline=(10,60,34),width=3)
        for n in range(4):
            x=cx+(-5.25+3.5*n)*k;p=sorted((Y(27),Y(32)));d.rectangle((x-9,p[0],x+9,p[1]),fill=wire[n])
        box(-7.5,7.5,9.8,19,G);box(-7.4,7.4,19,28.05,(40,170,98))
        for n in range(4):
            x=cx+(-5.25+3.5*n)*k;q=Y(22.6);R=1.2*k;d.ellipse((x-R,q-R,x+R,q+R),fill=(190,193,196));d.line((x-R*.7,q,x+R*.7,q),fill=(90,90,90),width=5)
y+=H+int(14*k);cap('Front, bare board');c.paste(f,(M,y));y+=H+40;cap('Back');c.paste(b,(M,y));y+=H+30
c=c.crop((0,0,c.width,y));c.resize((c.width*2//3,c.height*2//3),Image.LANCZOS).save('breakout-board.png')
