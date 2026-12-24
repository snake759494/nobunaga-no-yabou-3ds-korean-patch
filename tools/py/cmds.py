"""본편(상태저장 1)에서 명령을 하나씩 실행하며 화면을 모은다. cmds.py 메뉴 [항목...] ; 결과 _view/c_메뉴_항목_n.png"""
import sys,time,re;sys.path.insert(0,'scripts')
A=sys.argv; from play import *
M={'내정':(47,108),'군사':(129,108),'인사':(215,108),'대외':(47,150),'정보':(129,150)}
JP=re.compile('[ぁ-んァ-ヶ一-龥]')
def snap(n): r.save_screenshot('D:/3ds/노부나가의야망1/_work/_view/'+n+'.png')
def run(m,i,steps=9):
    load(1)
    try: objs.r.perf_stats()
    except Exception: time.sleep(1)
    tap(*M[m]); time.sleep(.6); t0=text()
    tap((47,129,215)[i%3],(88,130,172)[i//3]); time.sleep(.8); seen=[t0]; k=0; same=0
    for s in range(steps*2):
        t=text()
        if t not in seen:
            seen.append(t); same=0; k+=1
            if not re.search('명령을 내려|<필요|누구에게 명하|고르지 않',t): snap(f'c_{m}_{i}_{k}')
            if JP.search(t): print('일본어',m,i,t[:200])
        else: same+=1
        if k>=steps or same>3: break
        if '겠습니까' in t and '누구' not in t and '어느' not in t: tap(113,149); time.sleep(.3); tap(113,192)
        elif '누구' in t or '어느 무장' in t: hold(('A',)); time.sleep(.35); hold(('X',))
        elif same%2: hold(('X',))
        else: hold(('A',))
        time.sleep(.7)
    print(m,i,k,flush=True)
if __name__=='__main__':
    I=[int(x) for x in A[2:]] or range(8)
    for i in I: run(A[1],i)
