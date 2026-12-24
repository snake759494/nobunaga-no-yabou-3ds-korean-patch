"""병법 교서의 모든 질문·답을 넘기며 찍는다 → _view/Q탭_번호.png"""
import sys,time;sys.path.insert(0,'scripts');ARG=[tuple(map(int,a.split(','))) for a in sys.argv[1:]];sys.argv=['x']
from play import *
import objs
P='D:/3ds/노부나가의야망1/_work/_view/'
head=lambda:next((q[-1][:12] for q in objs.rows() if q[0]>60 and q[1]>40 and len(q[-1])>25),'')
tot=0
for tab,cat,cnt in ARG or [(0,0,9),(0,1,11),(0,2,16),(0,3,7),(0,4,9),(0,5,15),(1,0,14),(1,1,8),(1,2,5),(1,3,4),(1,4,6),(1,5,4),(1,6,3),(1,7,4),(2,0,6),(2,1,14),(2,2,24)]:
    load(1); time.sleep(.8); hold(('START',)); time.sleep(1.2); tap(160,138); time.sleep(1.4)
    for _ in range(tab): hold(('R',)); time.sleep(.6)
    hold(('A',)); time.sleep(.8)
    for _ in range(cat): hold(('R',)); time.sleep(.5)
    for k in range(cnt): r.save_screenshot(P+f'Q{tab}{cat}_{k:02d}.png'); time.sleep(.15); hold(('DOWN',)); time.sleep(.25)
