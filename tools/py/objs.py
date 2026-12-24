"""화면에 떠 있는 글자 객체 목록: 위치·폭·높이·글"""
import sys,struct;sys.path.insert(0,'scripts');sys.path.insert(0,'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
import ko
r=AzaharRPC(timeout=3)
P=[p for p,(t,n) in r.process_list().items() if t==0x40000000fb200]; r.set_process(P[0])
c=bytearray(ko._d); 
T=struct.unpack_from('<%dH'%0x2f00,open('_out/code.bin','rb').read(),ko.TBO); inv={}
for k,v in enumerate(T):
    if v!=0xffff and k<0x1f00: inv.setdefault((v&0x1fff)+0xa0,k+0x8100)
def ch(cell):
    if cell<0x60: return chr(cell+0x20)
    q=inv.get(cell)
    if q is None: return '?'
    if q in ko.C2H: return ko.C2H[q]
    try: return struct.pack('>H',q).decode('cp932')
    except: return '?'
def scan(lo,hi,vt=struct.pack('<I',0x2f0458)):
    R=[]
    for a in range(lo,hi,0x8000):
        try: b=r.read_memory(a,0x8000)
        except Exception: b=None
        if not b: continue
        i=b.find(vt)
        while i>=0:
            if i%4==0: R.append(a+i)
            i=b.find(vt,i+1)
    return R
def rows(lo=0x80a0000,hi=0x8320000):
    """[(x,y,폭,높이,정렬,끝,글)]"""
    C=scan(lo,hi); D={}; R=[]
    def rd(a,n):
        g=a&~0x7fff
        if g not in D: D[g]=r.read_memory(g,0x8000)
        o=a-g
        return D[g][o:o+n] if o+n<=0x8000 else D[g][o:]+rd(g+0x8000,n-(0x8000-o))
    O={}
    for a in C:
        m=rd(a,0x60); o,=struct.unpack_from('<I',m,0x50); x,y=struct.unpack_from('<hh',m,0x1c); u,v=struct.unpack_from('<HH',m,0x54)
        if o and m[0x13]&1: O.setdefault(o,[]).append((y,x,ch(v//14*73+(u//14)) if u|v else ' '))
    for o,L in sorted(O.items()):
        b=rd(o,0x40)
        if not struct.unpack_from('<I',b,0x3c)[0]: continue
        n,=struct.unpack_from('<H',b,0x1e); L.sort(); t=''.join(c for *_,c in L).strip()
        if t: R.append((*struct.unpack_from('<hhhh',b,0x14),b[0x38],max(x for _,x,_ in L)+14,t))
    return R
if __name__=='__main__':
    lo,hi=(int(x,16) for x in sys.argv[1:3]) if len(sys.argv)>2 else (0x80a0000,0x8320000)
    for x,y,w,h,al,e,t in rows(lo,hi): print((x,y),(w,h),'끝',e,'정렬',al,t)
