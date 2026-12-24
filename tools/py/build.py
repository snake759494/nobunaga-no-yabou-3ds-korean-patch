# 전체 빌드: _out/romfs/*, _out/code.bin, _out/exh.bin
import sys,os,re,json,struct,glob;sys.path.insert(0,'scripts')
import ko,msgx,nmsg,font
from batch import key,JP
from mac0 import M0
from chk import load,W,tw,wrap
from codetr import T as CT,F as FIX
LF=chr(10); OUT='_out'; E=ko.Enc(); WARN=[]
def out(p,b):
    p=f'{OUT}/{p}'; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b)
N=json.load(open('tr/names.json',encoding='utf8')); IDX={int(k):v for k,v in json.load(open('tr/msg_idx.json',encoding='utf8')).items()}
TR={}
for f in glob.glob('tr/out/[db]*.txt')+glob.glob('tr/fix.txt'):
    for k,v in load(f).items():
        if v.strip()!='=': TR[IDX[int(k)]]=v.rstrip()
def balance(t,w):
    L=wrap(t,w)
    while w>8 and len(wrap(t,w-1))==len(L): w-=1
    return wrap(t,w)
def enc_seg(t):
    o=b''
    for x in re.split(r'(<[^>]*>)',t):
        if x.startswith('<'):
            b=msgx.untag(x)
            if b is None: raise ValueError(x)
            o+=b
        else: o+=E.enc(x)
    return o
def layout(si,v,t):
    '''원문 짜임에 맞춰 줄바꿈'''
    if si in range(10,18): return balance(t.replace('|',' '),18)
    n=v.count(LF)+1
    if n>=4 or LF+'　' in v or t.count('|')>=2: return t.split('|')
    ow=max(W(re.sub('<[^>]*>','',x)) for x in v.split(LF)); w=18 if ow>16 else 16
    L=balance(t.replace('|',' '),w)
    if len(L)>max(2,n): WARN.append(f'줄수 {si} {len(L)}>{n} {t}')
    # 이름이 길면 칸을 넘칠 문장은 줄을 나누지 않는다(게임 안 줄바꿈 루틴이 낱말 단위로 나눔)
    full=[re.sub('<[^>]*>','',re.sub('<(성씨|대명|이름|무장)[^>]*>','가'*8,re.sub('<나라[^>]*>','가'*4,x))) for x in L]
    if len(L)>1 and max(W(x) for x in full)>16: FLOW.append(t); return [t.replace('|',' ')]
    return L
FLOW=[]
def message():
    res=[]; miss=[]
    for si,(b,o) in enumerate(nmsg.sections()):
        if si==26: res.append(b); continue
        done={}; parts=[]
        for i,p in enumerate(o):
            if p in done: parts.append(done[p]); continue
            e=min([x for x in o if x>p] or [len(b)]); m=b''
            for k,seg in msgx.sents(nmsg.tokens(b[p:e])):
                if k=='x': m+=b''.join(x for _,x in seg); continue
                v=msgx.view(seg)
                if si==0: v=''.join(x if kk=='t' else msgx.tag(x) for kk,x in seg)
                if not JP.search(re.sub('<[^>]*>','',v)):
                    for kk,x in seg: m+=x if kk=='c' else E.enc(x)
                elif si==0:
                    if v in M0: m+=enc_seg(M0[v])
                    elif i in msgx.KEEP or i<6: miss.append((si,i,v))
                    else: m+=enc_seg('')   # 어미 조각: 번역문에서는 부르지 않는다
                else:
                    t=TR.get(key(si,v))
                    if t is None: miss.append((si,i,v)); m+=E.enc('…'); continue
                    m+=enc_seg(LF.join(layout(si,v,t)))
            done[p]=m; parts.append(m)
        h=struct.pack('<H',len(o)); q=2+2*len(o); body=b''; pos={}
        for p,m in zip(o,parts):
            if p not in pos: pos[p]=q+len(body); body+=m
            h+=struct.pack('<H',pos[p])
        s=h+body; assert len(s)<0x10000,(si,len(s))
        if si==0: assert len(s)<=0x2000,len(s)
        res.append(s)
    print('자동 줄바꿈 문장',len(FLOW)); print('미번역',len(miss),miss[:12]); print('섹션 크기',[len(x) for x in res])
    return res
def z(b): return b.split(b'\0')[0].decode('cp932','replace')
def field(b,o,n,t,what=''):
    try: x=E.enc(t,n-1)
    except Exception as e: WARN.append(f'{what} {t} {e}'); return
    b[o:o+n]=x+bytes(n-len(x))
XN={'青山宗勝':'아오야마 무네카쓰','赤井直正':'아카이 나오마사','赤池長任':'아카이케 나가토','分部光嘉':'와케베 미쓰요시','渡辺了':'와타나베 사토루'}
def names():
    b=bytearray(open('romfs/scenario/common.snr','rb').read()); n=0
    for o in range(0x948,0xddc8-67,68):
        s,g=z(b[o:o+9]),z(b[o+9:o+18]); ys,yg=z(b[o+18:o+35]),z(b[o+35:o+52])
        if s+g in XN: S,G=XN[s+g].split(' ')
        else:
            S=N['S'].get(s+'|'+ys) if s else ''; G=N['G'].get(g+'|'+yg) if g else ''
        if S is None or G is None: WARN.append(f'이름 {o:x} {s!r} {g!r}'); continue
        n+=1; field(b,o,9,S,'성'); field(b,o+9,9,G,'이름'); field(b,o+18,17,S); field(b,o+35,17,G)
    for o in range(0xddc8,0xe378,28):
        t=z(b[o:o+5]); v=N['prov'][t]; field(b,o,5,v,'나라'); field(b,o+5,11,v,'나라 읽기')
    for o in range(0xe378,0xee70,44):
        t=z(b[o:o+13]); v=N['items'][t]; field(b,o,13,v,'다기'); field(b,o+13,17,v,'다기 읽기')
    for o in range(0x268,0x948,40):
        if o+9>0x948: break
        t=z(b[o:o+9])
        if t not in N['skill']: WARN.append(f'전술 {o:x} {t}'); continue
        v=N['skill'][t]; field(b,o,9,v,'전술'); field(b,o+9,17 if t=='不惜身命' else 16,v,'전술 읽기')
    print('무장',n); out('romfs/scenario/common.snr',bytes(b))
def pool(c):
    '''rodata 문자열 풀 재배치'''
    d=ko._d; S=[]; o=0x1f5d91; end=[(0x1f5d91,0x1f6385),(0x1f63de,0x1f6469),(0x1f8354,0x1f8398)]
    for a,e in end:
        o=a
        while o<e:
            q=d.index(0,o); S.append((o,d[o:q])); o=q+1
    P={}
    for i in range(0,len(d)-3,4):
        w,=struct.unpack_from('<I',d,i)
        if 0x2f5d91<=w<0x2f8398: P.setdefault(w-0x100000,[]).append(i)
    R=[]; 
    for o,s in S:
        for p in sorted(p for p in P if o<=p<=o+len(s)):
            t=d[p:o+len(s)].decode('cp932')
            if not t: WARN.append(f'빈 꼬리 {p:x}')
            if t in CT:
                m=len(t.encode('cp932'))
                while 1:
                    try: b=E.enc(CT[t],m); break
                    except OverflowError: m+=1
            else:
                b=t.encode('cp932')
                if JP.search(t): WARN.append(f'풀 {p:x} {t!r}')
            R.append((p,b+b'\0'))
        if not any(o<=p<=o+len(s) for p in P): WARN.append(f'참조 없음 {o:x} {s.decode("cp932")!r}')
    for a,e in end: c[a:e]=bytes(e-a)
    fr=[list(x) for x in end]; have={}; tot=0
    for p,b in sorted(R,key=lambda x:-len(x[1])):
        if b not in have:
            f=next((f for f in fr if f[1]-f[0]>=len(b)),None)
            assert f,('풀 넘침',p,len(b)); have[b]=f[0]; c[f[0]:f[0]+len(b)]=b; f[0]+=len(b); tot+=len(b)
        for i in P[p]: struct.pack_into('<I',c,i,have[b]+0x100000)
    print('풀',tot,'남음',sum(f[1]-f[0] for f in fr))
def code():
    c=bytearray(ko._d); ko.hook(c)
    for o,(n,t) in FIX.items():
        old=ko._d[o:o+n].split(b'\0')[0]; pad=ko._d[o+len(old)+1:o+n]
        if any(pad) and pad.strip(b'\xff'): n=len(old)+1
        field(c,o,n,t,'본문 문자열')
    pool(c)
    return c
if __name__=='__main__':
    names(); secs=message(); c=code()
    if os.path.exists('scripts/kbd1.py'): import kbd1; kbd1.patch(c,E)
    ko.table(c,E); print('토큰',len(E.tok))
    for i,s in enumerate(secs): out(f'romfs/msg/msgsec{i:02d}.dat',s)
    out('code.bin',bytes(c)); out('exh.bin',ko.exheader(open('exh.bin','rb').read()))
    os.makedirs(OUT+'/romfs/UI',exist_ok=True); font.build(OUT+'/romfs/UI/font.g1t')
    open('warn.txt','w',encoding='utf8').write('\n'.join(WARN)); print('경고',len(WARN)); print('\n'.join(WARN[:60]))
