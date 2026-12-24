# MESSAGE -> 번역 구간 분해
import sys;sys.path.insert(0,'scripts')
import nmsg,struct,re
# 섹션0 참조 중 태그로 남길 것(호칭 등). 나머지 어미 조각은 기본형 글자로 펼친다
KEEP={2,6,7,8,9,10,11,12,13,14,15,16,71,72,73,74,75}|set(range(76,88))
SUB={0x64:'성씨',0x65:'이름',0x66:'무장',0x67:'별명'}
def msgs():
    for si,(b,o) in enumerate(nmsg.sections()):
        for i,p in enumerate(o):
            e=min([x for x in o if x>p] or [len(b)]); yield si,i,b[p:e]
def isctl(x): return x==b'\5\5\5' or (x[0]==1 and x[1]!=0x43)
def sents(tk):
    out=[]
    for k,x in tk:
        kind='x' if k=='c' and isctl(x) else 's'
        if out and out[-1][0]==kind: out[-1][1].append((k,x))
        else: out.append((kind,[(k,x)]))
    return out
M0={}
def expand(n,depth=0):
    tk=M0.get(n); s=[];cur=[]
    for k,x in tk:
        if k=='c' and x==b'\5\5\5': s.append(cur);cur=[]
        else: cur.append((k,x))
    r=''
    for k,x in s[-1]:
        if k=='t': r+=x
        elif isctl(x): pass
        else: r+=tag(x,depth+1)
    return r
def tag(x,d=0):
    if x[:2]==b'\1\x43':
        n,=struct.unpack('<H',x[2:4])
        if n in KEEP: return f'<호{n}>'
        if n<1000: return expand(n,d)
        return f'<문{n}>'
    if x[:2]==b'\1\x4a': return f'<점{struct.unpack("<H",x[2:4])[0]}>'
    if x[:2]==b'\x1bC': return f'<색{chr(x[2])}>'
    if x[0]==2:
        if len(x)==3:
            v,k=x[1],x[2]
            if 1<=v<=4 and k==0x64: return f'<대명{v}>'
            if 5<=v<=8 and k in SUB: return f'<{SUB[k]}{v-4}>'
            if 9<=v<=12 and k==0x64: return f'<나라{v-8}>'
            if 13<=v<=16 and k==0x64: return f'<다기{v-12}>'
        if len(x)==2: return f'<값{x[1]:x}>'
    return '<'+x.hex()+'>'
def untag(t):
    m=re.fullmatch(r'<([가-힣]+)([0-9a-z]+)>',t)
    if not m: return bytes.fromhex(t[1:-1]) if re.fullmatch('<([0-9a-f]{2})+>',t) else None
    a,n=m.groups()
    if a in('호','문'): return b'\1\x43'+struct.pack('<H',int(n))
    if a=='점': return b'\1\x4a'+struct.pack('<H',int(n))
    if a=='색': return b'\x1bC'+n.encode()
    if a=='값': return bytes([2,int(n,16)])
    n=int(n)
    if a=='대명': return bytes([2,n,0x64])
    if a=='나라': return bytes([2,n+8,0x64])
    if a=='다기': return bytes([2,n+12,0x64])
    for k,v in SUB.items():
        if v==a: return bytes([2,n+4,k])
ALL=list(msgs())
for s,i,t in ALL:
    if s==0: M0[i]=nmsg.tokens(t)
def view(seg): return ''.join(x if k=='t' else tag(x) for k,x in seg)
def allseg():
    for s,i,t in ALL:
        j=0
        for k,seg in sents(nmsg.tokens(t)):
            if k=='s': yield s,i,j,seg; j+=1
if __name__=='__main__':
    import collections,json,random
    U=collections.OrderedDict()
    for s,i,j,seg in allseg(): U.setdefault(view(seg),[]).append((s,i,j))
    c=collections.Counter(); n=collections.Counter()
    for v,w in U.items():
        if w[0][0] and re.search('[ぁ-んァ-ヶ一-龥]',v): c[w[0][0]]+=len(v.replace('　','')); n[w[0][0]]+=1
    print(sum(n.values()),sum(c.values())); print(dict(c))
    tg=collections.Counter(re.sub(r'\d+','#',t) if t[1] in'문' else t for v in U for t in re.findall('<[^>]*>',v)); print(tg)
    assert all(untag(t) is not None for v in U for t in re.findall('<[^>]*>',v))
    O=json.load(open('../../노부나가의야망2/_work/tr/msg_idx.json',encoding='utf8')); inv={re.sub(r'\s','',v):k for k,v in O.items()}
    same=[v for v,w in U.items() if w[0][0] and re.sub(r'\s','',v) in inv]; print('노부2와 같은 글',len(same),sum(map(len,same)))
    for v in random.sample(list(U),8): print('---',U[v][0]);print(v)
