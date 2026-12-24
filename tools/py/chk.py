import sys,re,os,collections
HAN=set()
for a in range(0xb0,0xc9):
    for b in range(0xa1,0xff): HAN.add(bytes([a,b]).decode('euc-kr'))
PARTS=r'은\(는\)|이\(가\)|을\(를\)|과\(와\)|\(으\)로|아\(야\)|\(이\)'
def W(t): return sum(0.5 if ord(c)<128 else 1 for c in t)
TW={'성씨':3,'이름':4,'무장':8,'별명':4,'대명':5,'나라':3,'다기':6,'값':3,'문':4,'호':4,'색':0,'점':0}
def tw(t):
    t=re.sub(PARTS,'은',t); w=0
    for x in re.split('(<[^>]*>)',t):
        if x.startswith('<'):
            m=re.match('<([가-힣]+)',x); w+=TW.get(m[1],4) if m else 4
        else: w+=W(x)
    return w
def wrap(t,w):
    L=[];cur=''
    for word in t.split(' '):
        c=(cur+' '+word) if cur else word
        if tw(c)<=w or not cur: cur=c
        else: L.append(cur); cur=word
    return L+[cur]
def load(fn):
    d=collections.OrderedDict()
    for l in open(fn,encoding='utf-8-sig').read().split('\n'):
        if '\t' in l: a,b=l.split('\t',1); d[a.strip()]=b.rstrip('\r')
    return d
def helpish(j): return j.count('|')>=3 or '|　' in j
def check(n):
    a=load(f'tr/in/{n}.txt'); fn=f'tr/out/{n}.txt'; b=load(fn) if os.path.exists(fn) else {}; e=0
    for k,j in a.items():
        if k not in b: e+=1; print(k,'빠짐'); continue
        t=b[k]
        if t=='=': continue
        m=[]
        if sorted(re.findall('<[^>]*>',j))!=sorted(re.findall('<[^>]*>',t)): m.append('태그 불일치 '+j)
        if re.findall(r'%[-0-9]*[a-z%]|num\d',j)!=re.findall(r'%[-0-9]*[a-z%]|num\d',t): m.append('서식 불일치 '+j)
        bad={c for c in t if '가'<=c<='힣' and c not in HAN and c not in '슌햣' or '\u3040'<=c<='\u30ff' and c not in'・ー' or '\u3400'<=c<='\u9fff' or 'Ａ'<=c<='ｚ' or '０'<=c<='９'}
        if bad: m.append('못 쓰는 글자 '+''.join(bad))
        if re.search(r'(<(?!색)[^>]*>|%s)(은|는|을|를|와|과|로|가|이)(?=[ ,.|]|$)',t) or re.search(r'(<(?!색)[^>]*>|%s)(은|는|을|를)(?!\()',t): m.append('태그 뒤 조사 꼴: '+t)
        if not t.strip(): m.append('빈 번역')
        if n[0]=='b':
            if len(wrap(t.replace('|',' '),18))>4: m.append(f'4줄 초과({W(t)}칸): '+t)
        elif helpish(j):
            if t.count('|')>j.count('|'): m.append(f'줄 수 {t.count("|")+1}>{j.count("|")+1}: '+t)
            for x in t.split('|'):
                if tw(x)>18: m.append(f'줄이 김 {tw(x)}>18: '+x)
        else:
            mx=max(2,j.count('|')+1); mx=max(1,j.count('|')+1) if tw(t)<=16 else mx
            if len(wrap(t.replace('|',' '),16))>mx: m.append(f'{mx}줄(16칸) 초과: '+t)
        for x in m: e+=1; print(k,x)
    print(n,len(a),'오류',e); return e
if __name__=='__main__':
    for n in sys.argv[1:]: check(n)
