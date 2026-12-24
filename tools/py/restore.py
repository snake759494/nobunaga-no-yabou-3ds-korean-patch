"""저장소의 해시 사전(text/dict)과 사용자의 원본에서 빌드용 대조표를 되살린다.
_work 폴더에서: python scripts/restore.py <저장소>/text/dict [출력 폴더(기본 tr)]"""
import sys,os,re,json,hashlib;sys.path.insert(0,'scripts')
H=lambda s:hashlib.sha1(('nb1'+s).encode('utf8')).hexdigest()[:14]
if __name__=='__main__':
    D=sys.argv[1]; O=sys.argv[2] if len(sys.argv)>2 else 'tr'; os.makedirs(O,exist_ok=True)
    rd=lambda n:[l.rstrip('\n').split('\t') for l in open(f'{D}/{n}.txt',encoding='utf8')]
    import msgx
    from names import persons,z
    C=set(); d=open('code_dec.bin','rb').read(); B=open('romfs/scenario/common.snr','rb').read()
    for q in d[0x1c9000:0x1fe000].split(b'\0'):            # 실행 파일 문자열과 그 꼬리
        if len(q)<400:
            for k in range(len(q)):
                try: C.add(q[k:].decode('cp932'))
                except UnicodeDecodeError: pass
    for o,a,b,c,e in persons(): C|={a+'|'+c,b+'|'+e,a+b}
    for a,e,n,m in((0xe378,0xee70,44,13),(0xddc8,0xe378,28,5),(0x268,0x948,40,9)):
        for o in range(a,e,n): t=z(B[o:o+m]); C|={t,re.sub(r'^[ｦ-ﾟ]','',t)}
    norm=lambda v:'\n'.join(l.rstrip('　 ') for l in v.split('\n')).rstrip('\n')
    for s,i,j,seg in msgx.allseg():
        v=msgx.view(seg); C|={v,norm(v),norm(v).replace('\n',''),''.join(x if k=='t' else msgx.tag(x) for k,x in seg)}
    import nmsg
    b,o=list(nmsg.sections())[0]                              # 0번 구역(호칭 매크로)
    for p in o:
        e=min([x for x in o if x>p] or [len(b)])
        for k,seg in msgx.sents(nmsg.tokens(b[p:e])):
            if k!='x': C.add(''.join(x if kk=='t' else msgx.tag(x) for kk,x in seg))
    R={H(s):s for s in C}; miss=[]
    def g(h,w):
        if h not in R: miss.append(w)
        return R.get(h,'?'+h)
    N={}
    for k,h,b in rd('names'): N.setdefault(k,{})[g(h,('이름',k,b))]=b
    J=dict(names=N,msg_idx={k:g(h,('문장',k)) for k,h in rd('msg_idx')},code={g(h,('코드',b)):b for h,b in rd('code')},macro={g(h,('매크로',b)):b for h,b in rd('macro')},terms_ko={'terms':{}})
    for n,v in J.items(): json.dump(v,open(f'{O}/{n}.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    print('되살림',{n:len(v) for n,v in J.items()},'못 찾음',len(miss),miss[:40])
