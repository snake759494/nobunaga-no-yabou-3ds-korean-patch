import sys,os,json,re,collections;sys.path.insert(0,'scripts')
import msgx
N=json.load(open('tr/names.json',encoding='utf8'));TM=json.load(open('tr/terms_ko.json',encoding='utf8'))
G=dict(N['full'])
for d,m in((N['G'],2),(N['S'],2)):
    t={}
    for k,v in d.items(): t.setdefault(k.split('|')[0],set()).add(v)
    for k,v in t.items():
        if len(k)>=m and k not in G: G[k]='/'.join(sorted(v))
for d in(N['items'],N['skill'],N['prov'],TM['terms']): G.update({k:v for k,v in d.items() if len(k)>1 and k not in G})
RX=re.compile('|'.join(map(re.escape,sorted(G,key=len,reverse=True))))
def gl(t): return '용어: '+', '.join(f'{k}={G[k]}' for k,_ in collections.Counter(RX.findall(t)).most_common())
def norm(v): return '\n'.join(l.rstrip('　 ') for l in v.split('\n')).rstrip('\n')
def key(s,v): return norm(v).replace('\n','') if 10<=s<=17 else norm(v)
JP=re.compile('[ぁ-んァ-ヶ一-龥Ａ-Ｚａ-ｚ]')
def build():
    U=collections.OrderedDict()
    for s,i,j,seg in msgx.allseg():
        v=msgx.view(seg)
        if s in(0,26) or not JP.search(re.sub('<[^>]*>','',v)): continue
        U.setdefault(key(s,v),s)
    idx={};D=[];B=[]
    for n,(v,s) in enumerate(U.items(),1): idx[n]=v; (B if 10<=s<=17 else D).append((n,v))
    json.dump(idx,open('tr/msg_idx.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for pre,L,k in(('d',D,15),('b',B,9)):
        tot=sum(len(v) for _,v in L); cur=[];sz=0;f=1
        def fl():
            t='\n'.join(cur); open(f'tr/in/{pre}{f:02d}.txt','w',encoding='utf8').write(gl(t)+'\n\n'+t+'\n'); print(pre,f,len(cur),len(t))
        for n,v in L:
            cur.append(f'{n}\t'+v.replace('\n','|')); sz+=len(v)
            if sz>=tot*f/k and f<k: fl(); cur=[]; f+=1
        fl()
if __name__=='__main__': build()
