"""cheat.py own [남길 다이묘 번호...] : 다른 가문을 모두 내 가문(24=오다)으로"""
import sys,struct;sys.path.insert(0,'scripts');A=sys.argv;sys.argv=['x']
import objs;r=objs.r
def rd(a,n):
    o=b''
    while n>0: k=min(n,0x8000); o+=r.read_memory(a,k); a+=k; n-=k
    return o
def wr(a,b):
    for i in range(0,len(b),0x400): r.write_memory(a+i,b[i:i+0x400])
OF,DM,PV=0x33c4f6,0x3451d0,0x346620
def own(me=24,keep=()):
    b=bytearray(rd(OF-6,8*800)); prov=rd(PV,32*52); mv=0
    dm=[struct.unpack_from('<H',rd(DM,72*52),72*k)[0] for k in range(52)]
    for i in range(799):
        d=b[8*i+6]
        if d<52 and d!=me and d not in keep and dm[d]!=0xffff: b[8*i+6]=me; mv+=1
    wr(OF-6,bytes(b))
    for k in range(52):
        if prov[32*k+23] not in keep: wr(PV+32*k+23,bytes([me]))
    for d in range(52):
        if d!=me and d not in keep: wr(DM+72*d,b'\xff\xff')
    print('옮긴 무장',mv,'남은 다이묘',[d for d in range(52) if d in keep])
if __name__=='__main__':
    if A[1]=='show':
        b=rd(OF-6,8*800)
        for i in map(int,A[2:]): print(i,b[8*i:8*i+8].hex(' '))
    else: own(keep=[int(x) for x in A[2:]])
