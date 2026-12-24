import sys;sys.path.insert(0,'scripts')
import struct,numpy as np,g1t,dumpg,tex
from PIL import Image,ImageDraw
def info(n):
    b=open(f'romfs/bg/{n}Info.dat','rb').read(); c,=struct.unpack_from('<I',b); return [struct.unpack_from('<II',b,4+8*i) for i in range(c)]
class BG:
    def __init__(s,n): s.n=n; s.I=info(n); s.b=bytearray(open(f'romfs/bg/{n}.dat','rb').read())
    def get(s,i):
        z,o=s.I[i]; b=bytes(s.b[o:o+z]); return np.ascontiguousarray(dumpg.dec(b,g1t.load(b)[0])[::-1]).astype(np.uint8)
    def put(s,i,a):
        z,o=s.I[i]; t=g1t.load(bytes(s.b[o:o+z]))[0]; e=tex.encode(np.ascontiguousarray(a[::-1]),dumpg.FM[t[1]]); s.b[o+t[0]+8:o+t[0]+8+len(e)]=e
def sheets(n,ix,o,cols=5,sc=.62,cut=None):
    B=BG(n); L=[]
    for i in ix:
        m=Image.fromarray(B.get(i)).convert('RGB').crop((0,0,400,240)); m=m.resize((int(400*sc),int(240*sc)),Image.LANCZOS); ImageDraw.Draw(m).text((2,2),str(i),fill='yellow',stroke_width=2,stroke_fill='black'); L.append(m)
    w,h=L[0].size; S=Image.new('RGB',(cols*w,-(-len(L)//cols)*h))
    for k,m in enumerate(L): S.paste(m,(k%cols*w,k//cols*h))
    S.save(f'_view/{o}.png'); print(o,S.size)
if __name__=='__main__':
    a=sys.argv; sheets(a[2],range(int(a[3]),int(a[4])),a[1],int(a[5]) if len(a)>5 else 5,float(a[6]) if len(a)>6 else .62)
