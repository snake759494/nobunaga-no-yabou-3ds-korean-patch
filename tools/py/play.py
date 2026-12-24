"""자동 플레이: 타이틀 → 다이묘 선택 → 본편. play.py [시나리오0-4] [x,y] """
import sys,time;sys.path.insert(0,'scripts')
A=sys.argv; sys.argv=['x']
import objs
r=objs.r
def hold(b=(),touch=None,t=.15): r.set_input(buttons=b,circle_pad=None,touch=touch); time.sleep(t); r.set_input(); time.sleep(.12)
def tap(x,y): hold(touch=(x,y),t=.2)
def load(n):
    try: r.load_state(n)
    except Exception: pass
    for _ in range(60):
        time.sleep(1)
        try: r.perf_stats(); r.perf_stats(); time.sleep(1); return
        except Exception: pass
def text(): return ' '.join(q[-1] for q in objs.rows())
def wait(*k,n=20,act=None):
    for _ in range(n):
        t=text()
        for w in k:
            if w in t: return w
        if act: act()
        time.sleep(.4)
    r.save_screenshot('D:/3ds/노부나가의야망1/_work/_view/err.png'); raise SystemExit(f'기다림 실패 {k}: {t[:200]}')
if __name__=='__main__':
    sc=int(A[1]) if len(A)>1 else 0; xy=tuple(map(int,A[2].split(','))) if len(A)>2 else (160,168)
    wait('새로 게임을',act=lambda:hold(('START',)),n=30); time.sleep(1); tap(120,80); time.sleep(1); 
    wait('난세가','포위','비약','소식','군웅들',act=lambda:hold(('A',))); time.sleep(1); tap(160,48+30*sc)
    time.sleep(1.5); wait('담당할',act=lambda:(hold(('A',)),time.sleep(1.5))); time.sleep(1.2); tap(*xy); time.sleep(1.5); hold(('X',)); 
    wait('입문 또는'); time.sleep(.8); hold(('X',)); time.sleep(2.5); tap(160,145); time.sleep(4)
    wait('명령을 내려',act=lambda:hold(('A',)),n=60); print('본편'); r.save_state(1)
