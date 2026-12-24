"""번역문의 조사 받침 불일치·이중 공백·낱말 반복·존비 이상을 찾는다"""
import re,glob
def bat(c):
    c=ord(c)-0xac00; return c%28 if 0<=c<11172 else None
O=[]
for f in sorted(glob.glob('tr/out/*.txt')):
    for l in open(f,encoding='utf-8-sig'):
        if '\t' in l: k,t=l.rstrip('\n').split('\t',1); O.append((k,t))
from collections import Counter
C=Counter(); H={}
for k,t in O:
    p=re.sub('<[^>]*>','§',t).replace('|',' ')
    for m in re.finditer(r"([가-힣])([」』'）)\]]?)(을|를|은|는|과|와|이라|라)(?=[ ,.…!?]|$)",p):
        a,q,j=m.groups(); b=bat(a)
        if not q and j in('은','는','라','이라','과','와') : 
            w=re.search(r'[가-힣]+$',p[:m.end()]).group()
        else: w=re.search(r"[가-힣]*[」』'）)\]]?[가-힣]+$",p[:m.end()]).group()
        bad=(j in('을','은','과') and b==0) or (j in('를','와') and b) or (j=='는' and q and b) or (j=='이라' and q and b==0) or (j=='라' and q and b)
        if bad: C[w]+=1; H.setdefault(w,k)
    for m in re.finditer(r'  +|(?<![가-힣])([가-힣]{2,}) \1(?![가-힣])|[,.]{2,}|…\.|\s[,.!?]',p.replace('　','')): print('꼴',k,repr(m.group()),p[:60])
print(len(C)); print([(w,n,H[w]) for w,n in C.most_common(150)])
