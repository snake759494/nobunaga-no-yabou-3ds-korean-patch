"""전투 자동 진행. battle.py win|lose 초"""
import sys,time,struct,re;sys.path.insert(0,'scripts');ARG=sys.argv;sys.argv=['x','show']
import cheat as c
from play import *
from play import r
JP=re.compile('[ぁ-んァ-ヶ一-龥]'); seen=set(); k=0
def cheat(m):
    if m=='win':
        c.wr(0x3478c8,struct.pack('<I',0))
        for i in range(5):
            if struct.unpack('<H',c.rd(0x3478e0+16*i+4,2))[0]!=0xffff: c.wr(0x3478e0+16*i+6,struct.pack('<H',min(1,struct.unpack('<H',c.rd(0x3478e0+16*i+6,2))[0])))
        c.wr(0x3478cc,b'\0')
    elif m=='lose': c.wr(0x347944,struct.pack('<I',0)); c.wr(0x347948,b'\0'); [c.wr(0x34795c+16*i+6,struct.pack('<H',min(1,struct.unpack('<H',c.rd(0x34795c+16*i+6,2))[0]))) for i in range(6)]
T=time.time()+float(ARG[2]); last='';same=0;lt=0
while time.time()<T:
    R=objs.rows(); t=' '.join(q[-1] for q in R)
    if time.time()-lt>4 and ('명령을 내려' in t or not k): cheat(ARG[1]); lt=time.time()
    new=[q for q in R if (q[0],q[1],q[-1][:18]) not in seen and len(q[-1])>9 and '명령을 내려' not in q[-1]]
    for q in new: seen.add((q[0],q[1],q[-1][:18]))
    if JP.search(t): print('일본어!',[q for q in R if JP.search(q[-1])])
    if new: r.save_screenshot(f'D:/3ds/노부나가의야망1/_work/_view/b{k:03d}.png'); k+=1
    same=same+1 if t==last else 0; last=t
    if re.search('턴 동안|사기를 [0-9]|전술을 ',' '.join(q[-1] for q in R if q[1]<8)): hold(('B',)); time.sleep(.2); hold(('B',)); time.sleep(.2)
    elif '부대에 명령' in t or '에게 명령' in t: (hold(('B',)),time.sleep(.3),tap(113,149)) if ARG[1]!='out' else (hold(('X',)),time.sleep(.5),hold(('DOWN',)),hold(('DOWN',)),hold(('A',)),time.sleep(.5),tap(113,149),tap(113,192))
    elif '누구' in t or '어느 무장' in t: hold(('A',)); time.sleep(.3); hold(('X',))
    elif '겠습니까' in t: tap(113,149); tap(113,192)
    elif '명령을 내려' in t and 'xx' not in t and '행동력' in t and same>6: print('본편 복귀'); break
    elif same>5: hold(('X',) if same%2 else ('B',))
    else: hold(('A',))
    time.sleep(.15)
print('장면',k); print(last[:300])
