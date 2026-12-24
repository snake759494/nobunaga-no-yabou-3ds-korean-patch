import sys;sys.path.insert(0,'scripts')
import struct,glob,os,numpy as np,dumpg,tex
from bctex import _etc,MOD
def files(b):
    hs,=struct.unpack_from('<H',b,6); fo,fl,do=struct.unpack_from('<III',b,16); n,=struct.unpack_from('<I',b,fo+8); no=fo+12*n; R=[]; st=[(n,'')]
    for i in range(n):
        a,o,z=struct.unpack_from('<III',b,fo+12*i); p=no+(a&0xffffff); s=''
        while b[p:p+2]!=b'\0\0': s+=b[p:p+2].decode('utf-16-le'); p+=2
        while i>=st[-1][0] and len(st)>1: st.pop()
        if a>>24: st.append((z,st[-1][1]+s+'/' if s not in('','.') else st[-1][1]))
        else: R.append((st[-1][1]+s,o,z))
    return R
F={6:1,7:2,5:3,8:4,9:0,10:'e',11:'ea',13:11,3:5,1:8,0:7,2:9,12:10}
def head(c): return struct.unpack_from('<HHI',c,len(c)-12)   # w,h,fmt
def pot(v,m=8):
    k=m
    while k<v: k*=2
    return k
def clim(c):
    w,h,f=head(c); W,H=pot(w),pot(h); k=F[f]
    if k=='e': a=_etc(np.frombuffer(c,np.uint8,W*H//2),W,H,False,MOD)
    elif k=='ea': a=_etc(np.frombuffer(c,np.uint8,W*H),W,H,True,MOD)
    else: a=tex.decode(bytes(c),W,H,k)
    return np.asarray(a).astype(np.uint8),w,h,f
if __name__=='__main__':
    seen={}
    for p in sorted(glob.glob('romfs/Layout/*.arc')):
        b=open(p,'rb').read()
        L=[(n,z,head(b[o:o+z])) for n,o,z in files(b) if n.endswith('.bclim')]; k=tuple((n,z) for n,z,_ in L)
        if k in seen and 'tacuse' in p: print(os.path.basename(p),'=',seen[k]); continue
        seen[k]=os.path.basename(p); print(os.path.basename(p),[(n.split('/')[-1],*h) for n,z,h in L])
