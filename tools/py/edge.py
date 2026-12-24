"""한글로 바꾼 투명 그림에서 원본은 비어 있던 가장자리에 새 그림이 닿는(잘림 의심) 것을 찾는다"""
import sys,glob,os;sys.path.insert(0,'scripts');ME,N=int(sys.argv[1]),int(sys.argv[2]);sys.argv=['x']
import dumpg,g1t,numpy as np
D=lambda b,t:np.ascontiguousarray(dumpg.dec(b,t)[::-1]).astype(int)
for f in sorted(glob.glob('_out/romfs/obj/*.g1t'))[ME::N]:
    n=os.path.basename(f)[:-4]; a=open(f'romfs/obj/{n}.g1t','rb').read(); b=open(f,'rb').read()
    if a==b: continue
    for i,(s,t) in enumerate(zip(g1t.load(a),g1t.load(b))):
        A,B=D(a,s),D(b,t)
        if A.shape[2]<4 or (A==B).all(): continue
        for e,x,y in(('위',A[0],B[0]),('아래',A[-1],B[-1]),('왼',A[:,0],B[:,0]),('오른',A[:,-1],B[:,-1])):
            k=((y[:,3]>150)&(x[:,3]<60)).sum()
            if k>=3: print(n,i,B.shape[1::-1],e,k)
