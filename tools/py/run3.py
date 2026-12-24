"""긴 진행기. run3.py 접두사 초 모드 [시작상태]   모드: doom(우리 병력 1·이웃 강함) plain rich
새 글이 나올 때마다 찍고, 일본어·이상한 글자·넘침 의심을 기록한다"""
import sys,time,struct,re,os;sys.path.insert(0,'scripts');ARG=sys.argv[1:];sys.argv=['x','show']
import cheat as c
from play import *
A=ARG; P,SEC,MODE=A[0],float(A[1]),A[2]; JP=re.compile('[ぁ-んァ-ヶ一-龥]')
SEEN='_view/seen.txt'; seen=set(open(SEEN,encoding='utf8').read().split('\n')) if os.path.exists(SEEN) else set()
if len(A)>3 and A[3]!='-': load(int(A[3]))
me=int(A[4]) if len(A)>4 else 24
def cheat():
    pv=c.rd(c.PV,32*52)
    for k in range(52):
        o=pv[32*k+23]
        if MODE.startswith('one'):   # one27: 27번 나라만 약하게
            if o==me and k==int(MODE[3:]): c.wr(c.PV+32*k+14,struct.pack('<H',1)); c.wr(c.PV+32*k+12,struct.pack('<H',1)); c.wr(c.PV+32*k+4,struct.pack('<H',5))
            elif o==me: c.wr(c.PV+32*k+14,struct.pack('<H',900))
            else: c.wr(c.PV+32*k+2,struct.pack('<HH',2000,3000)); c.wr(c.PV+32*k+14,struct.pack('<H',600))
        elif MODE=='doom':
            a=struct.pack('<H',1 if o==me else 600); c.wr(c.PV+32*k+14,a); 
            if o==me: c.wr(c.PV+32*k+12,struct.pack('<H',1)); c.wr(c.PV+32*k+4,struct.pack('<H',5))
            else: c.wr(c.PV+32*k+4,struct.pack('<H',3000)); c.wr(c.PV+32*k+2,struct.pack('<H',2000))
        elif MODE=='rich' and o==me: c.wr(c.PV+32*k+2,struct.pack('<HH',5000,5000)); c.wr(c.PV+32*k+14,struct.pack('<H',900))
T=time.time()+SEC; k=0; last=''; same=0; turns=0; log=open('_view/'+P+'.txt','a',encoding='utf8')
norm=lambda s:re.sub(r'\d+','#',s)[:26]
while time.time()<T:
    try: R=objs.rows()
    except Exception: time.sleep(.5); continue
    t=' '.join(q[-1] for q in R); h=' '.join(q[-1] for q in R if q[1]<8 and q[2]==320)
    new=[q for q in R if len(q[-1])>6 and norm(q[-1]) not in seen]
    if JP.search(t) or '?' in t.replace('까?','').replace('요?','') and 0: print('일본어!',k,[q for q in R if JP.search(q[-1])])
    if new:
        r.save_screenshot(f'D:/3ds/노부나가의야망1/_work/_view/{P}{k:03d}.png')
        for q in new: seen.add(norm(q[-1])); log.write(f'{k} {q[0]},{q[1]} w{q[5]} {q[-1][:90]}\n')
        k+=1
    same=same+1 if t==last else 0; last=t
    if any(re.match('.{1,7}에 명령을 내려',q[-1]) for q in R if q[1]<8 and q[2]==320):
        cheat(); turns+=1; tap(215,150)
        for _ in range(8):
            time.sleep(.35)
            if '마칩니다' in text() and '겠습니까' in text(): break
        tap(113,150); time.sleep(.6)
    elif MODE.startswith('one') and ('침공해' in t or '쳐들어' in t or '수비' in h): print('침공',t[:120]); break
    elif any(re.match('.{1,14}에게 명령을 내려',q[-1]) for q in R if q[1]<8 and q[2]==320): hold(('B',)); time.sleep(.5); tap(113,149); time.sleep(.3)
    elif re.search('(누구에게|어느|무엇을|몇 ).{0,14}(겠습니까|시오)',h[:30]): hold(('B',)); time.sleep(.4)
    elif '명하시겠습니까' in t or re.search('.{1,8}[<＜]필요',h): hold(('B',)); time.sleep(.4)
    elif re.search('겠습.{0,3}니.{0,3}까',t) and same: tap(113,149); time.sleep(.3)
    elif same>8: hold([('X',),('B',),('A',)][same%3]); time.sleep(.2)
    else: hold(('A',)); time.sleep(.2)
open(SEEN,'w',encoding='utf8').write('\n'.join(sorted(seen))); print(P,'턴',turns,'장면',k,'끝:',last[:160])
