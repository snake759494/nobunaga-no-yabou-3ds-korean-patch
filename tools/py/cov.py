"""이벤트 문장 가운데 화면에서 본 것/못 본 것: cov.py 시작 끝"""
import re,sys,glob
nz=lambda s:re.sub(r'<[^>]*>|\([^)]*\)|[\s|　·…,.!?]','',s)
V=nz(' '.join(open(f,encoding='utf8').read() for f in glob.glob('_view/EV*.txt')))
for f in sorted(glob.glob('tr/out/*.txt')):
    for l in open(f,encoding='utf-8-sig'):
        if '\t' in l:
            k,t=l.rstrip('\n').split('\t',1)
            if int(sys.argv[1])<=int(k)<=int(sys.argv[2]):
                a=nz(re.split('<',re.sub('^(<[^>]*>)+','',t))[0])[:9]
                if len(a)>3 and a not in V: print(k,t[:60])
