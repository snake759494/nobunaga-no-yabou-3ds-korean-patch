"""턴을 자동으로 넘기며 화면 글을 모은다. auto.py 초"""
import sys,time,re;sys.path.insert(0,'scripts')
A=sys.argv; import play; from play import *
JP=re.compile('[ぁ-んァ-ヶ一-龥]'); seen=set(); T=time.time()+float(A[1]); n=k=0; last=''; same=0
log=open('_view/auto.txt','a',encoding='utf8'); shots=[]
def shot(t):
    global k
    p=f'_view/au{k:03d}.png'; r.save_screenshot('D:/3ds/노부나가의야망1/_work/'+p); k+=1
while time.time()<T:
    try: R=objs.rows()
    except Exception as e: time.sleep(.5); continue
    t=' '.join(q[-1] for q in R); new=[q for q in R if (q[0],q[1],q[-1]) not in seen]
    for q in new:
        seen.add((q[0],q[1],q[-1])); f=''
        if JP.search(q[-1]): f='일본어!'
        if q[2]<320 and q[0]+q[5]>q[0]+q[2]+30: f+='넘침?'
        log.write(f'{q[0]},{q[1]} {q[2]}x{q[3]} {q[-1]} {f}\n')
        if '일본' in f: print(f,q)
    if any(len(q[-1])>14 for q in new): shot(t)
    same=same+1 if t==last else 0; last=t
    if '명령을 내려' in t: n+=1; tap(215,150); time.sleep(.9); tap(113,149); time.sleep(.6)
    elif '필요 행동력' in t or '어느 ' in t or '누구' in t: hold(('B',)); time.sleep(.5)
    elif '겠습니까' in t : (tap(113,149),tap(113,192)); time.sleep(.3)
    elif same>8: hold(('B',) if same%3 else ('X',))
    else: hold(('A',)); time.sleep(.25)
print('턴',n,'글',len(seen),'장면',k)
