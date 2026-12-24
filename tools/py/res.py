"""군웅쟁패 결과 화면 촬영. res.py win|lose"""
import sys,time,struct;sys.path.insert(0,'scripts');M=sys.argv[1];sys.argv=['x','show']
import cheat as c
from play import *
from play import r
S=lambda n:r.save_screenshot('D:/3ds/노부나가의야망1/_work/_view/'+n+'.png')
top=lambda:' '.join(q[-1] for q in objs.rows() if q[1]<8 and q[2]==320)
load(5); T=time.time()
def cheat():
    if M!='win': c.wr(0x3478a0,c.rd(0x3478a0,3)+bytes([55]))
    else:
        for i in range(6): c.wr(0x3478e6+16*i,struct.pack('<H',1))
        c.wr(0x3478cc,b'\0')
while time.time()-T<60 and '에게 명령' not in top(): hold(('A',)); time.sleep(.25)
cheat(); k=0; idle=0
n=0
while time.time()-T<50 and k<34:
    t=top()
    if '에게 명령' in t: n=0; M=='win' and cheat(); hold(('B',)); time.sleep(.4); tap(113,149); time.sleep(.4); continue
    n+=1
    if n>5: S(f'{M[0]}r{k:02d}'); k+=1; time.sleep(.7)       # 명령 화면이 한동안 안 나오면 결과로 본다
    if n>9 and n%2: hold(('A',))
    if '진군할' in t: break
    time.sleep(.3)
print(M,k)
