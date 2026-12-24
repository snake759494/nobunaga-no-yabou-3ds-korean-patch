"""부팅→스타트 메뉴('처음부터' 선택)까지 가서 상태 7 저장"""
import sys,time;sys.path.insert(0,'scripts');sys.argv=['x']
from play import *
import objs
tx=lambda:' '.join(q[-1] for q in objs.rows())
for _ in range(60):
    t=tx()
    if '새로 게임을' in t or '이어서 하기' in t or '저장된 게임' in t: break
    hold(('START',)); time.sleep(1)
time.sleep(1)
for _ in range(6):
    if '새로 게임을 시작' in tx(): break
    hold(('RIGHT',)); time.sleep(.8)
print(tx()[:50]); r.save_state(7); time.sleep(2)
