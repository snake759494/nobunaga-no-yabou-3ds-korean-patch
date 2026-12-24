"""신무장 화면이 끼어도 본편까지: begin.py [x,y] [저장번호]  (시나리오를 고른 뒤 어디서든)"""
import sys,time;sys.path.insert(0,'scripts');ARG=sys.argv[1:]
from play import *
XY=tuple(map(int,ARG[0].split(","))) if ARG else (160,168)
CY=[XY,(159,148),(147,164),(160,168),(131,163),(200,150),(120,170)]; nt=0
for k in range(70):
    t=text()
    if '명령을 내려' in t: break
    if '담당할 다이묘' in t: tap(*CY[nt%len(CY)]); nt+=1; time.sleep(1); hold(('X',)); time.sleep(1.2)
    elif '신무장 등장시키기' in t: hold(('X',)); time.sleep(1.5)
    elif '입문 또는' in t: hold(('X',)); time.sleep(1.5); tap(160,145); time.sleep(1.5)
    else: hold(('A',)); time.sleep(.5)
    if k%6==5: r.save_screenshot(f'D:/3ds/노부나가의야망1/_work/_view/b{k//6}.png'); 
print(k,text()[:120]); r.save_screenshot('D:/3ds/노부나가의야망1/_work/_view/g0.png')
if len(ARG)>1 and '명령을 내려' in text(): print('저장',r.save_state(int(ARG[1])))
