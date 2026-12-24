"""통일 뒤 엔딩 전체 촬영: endrun.py 초"""
import sys,time,re;sys.path.insert(0,'scripts');SEC=float(sys.argv[1]);sys.argv=['x']
from play import *
import objs,hashlib
from PIL import Image,ImageChops
P='D:/3ds/노부나가의야망1/_work/_view/'
T=time.time()+SEC; n=0; prev=None; last=''
while time.time()<T:
    try: R=objs.rows()
    except Exception: R=[]
    if any(re.match('.{1,7}에 명령을 내려',q[-1]) for q in R if q[1]<8 and q[2]==320) and n<3:
        tap(215,150); time.sleep(1.2); tap(113,150); time.sleep(1); 
    r.save_screenshot(P+'e_.png'); time.sleep(.25)
    try: m=Image.open(P+'e_.png').convert('RGB').resize((200,240)); m.load()
    except Exception: continue
    d=9999 if prev is None else sum(ImageChops.difference(m,prev).convert('L').histogram()[30:])
    if d>250: Image.open(P+'e_.png').save(P+f'EN{n:03d}.png'); n+=1; prev=m; same=0
    else:
        hold(('A',)); time.sleep(.2)
print(n)
