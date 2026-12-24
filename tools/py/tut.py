"""튜토리얼 장별 자동 진행. tut.py 장번호(1-9)... """
import sys,time,re;sys.path.insert(0,'scripts');ARG=sys.argv[1:];sys.argv=['x']
from play import *
JP=re.compile('[ぁ-んァ-ヶ一-龥]')
for n in map(int,ARG):
    load(7); tap(270,80); time.sleep(1.8); i=n-1; tap((60,160,262)[i%3],(55,115,175)[i//3]); time.sleep(.6)
    if i: hold(('A',))
    time.sleep(1); seen=set(); k=0; same=0; last=''; T=time.time()+34
    while time.time()<T and same<14:
        R=objs.rows(); t='|'.join(q[-1] for q in R)
        if JP.search(t): print('일본어',n,[q for q in R if JP.search(q[-1])])
        new=[q for q in R if len(q[-1])>9 and q[-1][:14] not in seen]
        for q in new: seen.add(q[-1][:14])
        if new: r.save_screenshot(f'D:/3ds/노부나가의야망1/_work/_view/t{n}_{k:03d}.png'); k+=1
        same=same+1 if t==last else 0; last=t; hold(('A',)); time.sleep(.2)
    print(n,k,same,flush=True)
