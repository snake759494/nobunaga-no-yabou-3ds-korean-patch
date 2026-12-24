import sys;sys.path.insert(0,'scripts')
import bgspec,bgi,numpy as np
from PIL import Image,ImageDraw
A=bgi.BG('GrpBG'); S=type('N',(),{})
import struct
class B2(bgi.BG): pass
K=bgi.BG('GrpBG'); K.b=bytearray(open(sys.argv[1] if len(sys.argv)>1 else '_out/romfs/bg/GrpBG.dat','rb').read())
i=open('_out/romfs/bg/GrpBGInfo.dat','rb').read(); K.I=[struct.unpack_from('<II',i,4+8*j) for j in range(103)]
T=sorted(bgspec.TT); o=Image.new('RGB',(3*620,7*140),(255,0,255)); d=ImageDraw.Draw(o)
for n,t in enumerate(T):
    x,y=n%3*620,n//3*140
    for k,B in enumerate((A,K)): o.paste(Image.fromarray(B.get(t)[:32,:200,:3]).resize((600,96*2//3+2),0),(x,y+k*68))
    d.text((x+580,y),str(t),fill=(255,255,0))
o.save('_view/ttl.png')
