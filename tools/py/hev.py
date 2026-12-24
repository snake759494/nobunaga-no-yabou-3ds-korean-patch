"""역사 이벤트 강제 재생: hev.py 번호...  0~11 = 실행표, 12·13 = 연례. 새 글마다 _view/EV번호_순서.png"""
import sys,struct,re,time;sys.path.insert(0,'scripts');OP=dict(x.split('=') for x in sys.argv[1:] if '=' in x); EVS=[int(x,0) for x in sys.argv[1:] if '=' not in x];sys.argv=['x','show']
import cheat as c, objs
from play import *
CB=open('_out/code.bin','rb').read(); g=CB.find(struct.pack('<II',0xe3a00001,0xe12fff1e)); assert g%4==0; g+=0x100000
JP=re.compile('[ぁ-んァ-ヶ一-龥]')
for e in EVS:
    load(int(OP.get('st',1))); time.sleep(.6)
    if 'dm' in OP: d,o=map(int,OP['dm'].split(':')); c.wr(c.DM+72*d,struct.pack('<H',o)); c.wr(c.OF+8*o,bytes([d]))
    if 'pl' in OP:
        for d in range(52): a=c.DM+72*d+71; b=c.rd(a,1)[0]; c.wr(a,bytes([b&0x7f|(0x80 if d==int(OP['pl']) else 0)]))
    tag=OP.get('t',f'{e:02d}') ; ck,ex=(0x30cc98,0x30ccc8) if e<12 else (0x30cc70,0x30cc78); k=e if e<12 else e-12
    f=e if e>255 else struct.unpack_from('<I',CB,ex-0x100000+4*k)[0]
    c.wr(ck,struct.pack('<I',g)); c.wr(ex,struct.pack('<I',f))
    c.wr(0x32f02c,bytes([c.rd(0x32f02c,1)[0]|2])); c.wr(0x32f037,bytes([c.rd(0x32f037,1)[0]-1]))
    tap(215,150)
    for _ in range(10):
        time.sleep(.35)
        if '마칩니다' in text(): break
    tap(113,150); time.sleep(.2); n=0; S=set(); T=time.time()+150; log=open(f'_view/EV{tag}.txt','w',encoding='utf8'); last=None; ok=False; tn=int(OP.get('tn',0))
    while time.time()<T:
        try: R=objs.rows()
        except Exception: time.sleep(.3); continue
        L=[q for q in R if len(q[-1])>4 and q[1]>60 and q[2]<330]; key=tuple(q[-1][:44] for q in L)
        if any(re.match('.{1,7}에 명령을 내려',q[-1]) for q in R if q[1]<8 and q[2]==320):
            if tn<=0: ok=True; break
            tn-=1; tap(215,150)
            for _ in range(10):
                time.sleep(.3)
                if '마칩니다' in text(): break
            tap(113,150); time.sleep(.6); continue
        if key!=last: last=key; time.sleep(.15); continue
        if key and key not in S:
            S.add(key); r.save_screenshot(f'D:/3ds/노부나가의야망1/_work/_view/EV{tag}_{n:02d}.png'); n+=1; log.write(' / '.join(key)+'\n'); log.flush()
            if JP.search(' '.join(key)): print('일본어',e,key)
        if any(re.search('겠.{0,4}습.{0,4}니.{0,4}까|용서하|여시|거두시|만나시|맺으시|실행하시',q[-1][:60]) for q in L): (time.sleep(.6),tap(206,149),time.sleep(.6),tap(206,149)) if 'no' in OP and any(re.search('용서하|막부|여시|실행하',q[-1][:60]) for q in L) and not any('명령을' in q[-1][:40] for q in L) else tap(113,149); time.sleep(.25)
        else: hold(('A',))
        time.sleep(.12)
    log.close(); print(e,hex(f),'장면',n,'끝' if ok else '시간초과',flush=True)
