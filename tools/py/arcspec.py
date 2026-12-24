"""Layout/*.arc 속 글자 그림(전술 컷인, 목표 달성/실패, 계절, 타이틀) 한글화"""
import sys,os,glob,hashlib;sys.path.insert(0,'scripts')
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import darc,struct,numpy as np,tex,im,txt
from PIL import Image,ImageFilter
SK='속공 질풍 간파 월벽 대/회/군 급습 고무 진정 도발 혼란 유언 화공 수공 화우 위광 허보 투척/폭/탄 조/야/복 창벽 창차 파/성/추 미카/와/혼 일/령/구/족 난전 활/자세 불/화살 일제/사격 화살/비 돌파 돌진 풍/림/화/산 맹진 수레/바퀴진 저격 우중/사격 연격 삼/단/사/격 조격 대통 구니/쿠즈시'.split()
def style(a):
    """원본 글자의 채움 그라데이션과 외곽선 색"""
    l=a[...,:3].astype(int).mean(2); op=a[...,3]>200; B=op&(l>=np.percentile(l[op],62)); D=op&(l<=np.percentile(l[op],7)); f=[]; ys=np.where(B.any(1))[0]
    for r in np.array_split(ys,4): g=B[r]; f.append(tuple(np.median(a[r][g][:,:3],0)))
    return f,tuple(np.median(a[D][:,:3],0)),im.bb(op)
def style2(a):
    """전술 글자: 채움은 획 안쪽(가장자리 흰 테 제외) 색, 테두리는 바깥 짙은 띠의 색"""
    l=a[...,:3].astype(int).mean(2); c=a[...,:3].astype(int); al=a[...,3]; B=(al>235)&(l>150); ys=np.where(B.any(1))[0]; f=[]
    for r in np.array_split(ys,4):
        q=c[r][B[r]]; v=q.mean(1); f.append(tuple(np.median(q[(v<=np.percentile(v,60))&(v>=np.percentile(v,10))],0)))
    d=(al>90)&(l<120); return f,tuple(np.median(a[d][:,:3],0)),im.bb(al>200)
def draw(a,t,w,h,box=None,W=None,st=3,glow=1.5,f=None,ln=None,h_=None,hs=1.0,wide=0):
    F,L,b=(style2 if wide else style)(a[:h,:w]); F=f or F; L=ln or L; x0,y0,x1,y1=box or b
    if y1-y0<40: y0,y1=(y0+y1)//2-26,(y0+y1)//2+26
    out=Image.new('RGBA',(a.shape[1],a.shape[0]))
    r=txt.fit(t,W or w-4,h_ or y1-y0,hs=hs,stroke=st,fill=F,line=L,ref='활'); cx=(x0+x1)/2; cy=(y0+y1)/2; x=round(max(0,min(cx-r.width/2,w-r.width))); y=round(max(0,min(cy-r.height/2,h-r.height)))
    g=Image.new('RGBA',out.size); g.paste(r,(x,y)); m=np.array((g.filter(ImageFilter.MaxFilter(wide)) if wide else g).filter(ImageFilter.GaussianBlur(glow))).astype(float); m[...,3]=np.minimum(255,m[...,3]*(1.3 if wide else 1.1)); m[...,:3]=L; out=Image.alpha_composite(out,Image.fromarray(m.astype(np.uint8))); return np.array(Image.alpha_composite(out,g))
def season(a,t,w,h):
    q=a[:h,:w].copy(); l=q[...,:3].astype(int)
    return q
CA={}
def patch(arc,fn):
    b=bytearray(open(f'romfs/Layout/{arc}.arc','rb').read()); n=0
    for nm,o,z in darc.files(bytes(b)):
        if not nm.endswith('.bclim'): continue
        s=nm.split('/')[-1][:-6]; f=fn(s)
        if f is None: continue
        c=bytes(b[o:o+z]); k=(hashlib.md5(c).hexdigest(),f[0])
        if k not in CA: a,w,h,fm=darc.clim(c); CA[k]=tex.encode(np.ascontiguousarray(f[1](a,w,h)),darc.F[fm])
        b[o:o+len(CA[k])]=CA[k]; n+=1
    return b,n
def save(arc,b): os.makedirs('_out/romfs/Layout',exist_ok=True); open(f'_out/romfs/Layout/{arc}.arc','wb').write(b)
def replace(b,name,new):
    """darc 안 파일을 끝에 새로 붙이고 표를 고친다"""
    fo,=struct.unpack_from('<I',b,16); 
    for i in range(struct.unpack_from('<I',b,fo+8)[0]):
        a,o,z=struct.unpack_from('<III',b,fo+12*i)
        if a>>24==0:
            for nm,oo,zz in darc.files(bytes(b)):
                if oo==o and zz==z and nm.endswith(name):
                    b+=b'\0'*(-len(b)%128); struct.pack_into('<II',b,fo+12*i+4,len(b),len(new)); b+=new; struct.pack_into('<I',b,12,len(b)); return b
    raise KeyError(name)
def tactics():
    for i,s in enumerate(SK,1):
        P=s.split('/') if '/' in s else list(s)
        for j in(0,1):
            arc=f'war_eff_tacuse_{i:02d}_{j}'; b0=open(f'romfs/Layout/{arc}.arc','rb').read(); G=[x[0].split('/')[-1][:-6] for x in darc.files(b0) if 'war_mrk_tac' in x[0] and x[0].endswith('.bclim')]
            # 배치 순서: bclyt 창 이름 순서대로 어떤 텍스처를 쓰는지(번호 순)
            if len(G)!=len(P): print('글자 수 다름',arc,G,P); continue
            G.sort(key=lambda x:x[-2:]); M=dict(zip(G,P))
            def fn(n):
                if n in M: t=M[n]; return (t,lambda a,w,h,t=t:draw(a,t,w,h,box=[34-26,34-26,34+26,34+26] if len(t)>1 else None,W=62 if len(t)>1 else 60,st=2.4,h_=None if len(t)==1 else (44 if len(t)==2 else 36),hs=1.12,wide=5))
                if 'senjutu' in n:
                    import goal; b_=(j==0); return ('전술',lambda a,w,h:goal.glyph('전술',[10,9,110,58],[(65,115,180),(45,75,165),(20,25,145),(0,0,130)] if b_ else [(215,55,55),(190,35,35),(145,8,8),(125,0,0)],(180,228,242) if b_ else (245,185,185),(255,255,255))(a,w,h))
            b,n=patch(arc,fn); save(arc,b)
ORDER={}
def others():
    import goal; goal.run()
    for k,t in(('spring','봄'),('summer','여름'),('autumn','가을'),('winter','겨울')):
        def fn(n,t=t):
            if not n.startswith('main_eff_season'): return
            def g(a,w,h):
                l=a[...,:3].astype(int); q=a[:h,:w]; S=SEA[t]; c=np.array(S[2]); d=abs(q[...,:3].astype(int)-c).sum(2)
                z=np.zeros((h,w),bool); x0,y0,x1,y1=S[0]; z[y0:y1,x0:x1]=1; M=im.cv2.dilate((z&(d<S[3])&(q[...,3]>60)).astype(np.uint8),im.K3,iterations=1); cs,_=im.cv2.findContours(M,im.cv2.RETR_EXTERNAL,im.cv2.CHAIN_APPROX_NONE); M=im.cv2.drawContours(np.zeros_like(M),[c for c in cs if im.cv2.contourArea(c)>25],-1,1,-1)
                al=im.cv2.inpaint(np.ascontiguousarray(q[...,3]),M,3,im.cv2.INPAINT_TELEA); rgb=im.cv2.inpaint(np.ascontiguousarray(q[...,:3]),(M|(q[...,3]<8)).astype(np.uint8),3,im.cv2.INPAINT_TELEA); q[M>0,:3]=rgb[M>0]; q[M>0,3]=al[M>0]
                m=Image.fromarray(a); r=txt.fit(t,64,46,stroke=2.6,fill=S[1],line=S[2],hs=1.0,ref='활'); gl=Image.new('RGBA',m.size); X=(x0+x1-r.width)//2; Y=(y0+y1-r.height)//2; gl.paste(r,(X,Y)); gg=np.array(gl.filter(ImageFilter.GaussianBlur(1.6))); gg[...,:3]=S[2]; m=Image.alpha_composite(Image.alpha_composite(m,Image.fromarray(gg)),gl); return np.array(m)
            return (t,g)
        b,_=patch('season_'+k,fn); save('season_'+k,b)
    b,_=patch('main',lambda n:('이어',lambda a,w,h:(im.icon(a,[[int(x*w/64) for x in z] for z in ([3,17,26,37],[26,30,38,44],[16,41,43,61])],[('이어',4,20,38,40),('하기',18,42,52,62)]),a)[1]) if n=='01' else None); save('main',b)
SEA={'봄':([32,9,93,69],[(255,250,253),(250,195,215),(243,140,175)],(136,17,0),110),'여름':([36,9,89,68],[(235,250,242),(175,220,180),(110,175,95)],(0,85,17),95),'가을':([35,12,93,71],[(235,145,55),(205,95,45),(160,55,35)],(85,40,0),75),'겨울':([33,9,97,69],[(235,255,255),(205,240,245),(145,205,215)],(0,17,85),130)}
def title():
    b=bytearray(open('romfs/Layout/sho_main_title_up.arc','rb').read()); D={n:(o,z) for n,o,z in darc.files(bytes(b))}
    k=[n for n in D if n.endswith('sho_main_title_right.bclim')][0]; o,z=D[k]; c=bytes(b[o:o+z]); a,w,h,fm=darc.clim(c); new=np.zeros((64,a.shape[1],4),np.uint8); new[40:60]=a[:20]
    m=Image.fromarray(new); r=txt.render('노부나가의 야망',23,stroke=2,fill=[(255,248,205),(240,205,105),(190,130,35)],line=(25,18,8)); txt.over(m,r,160-r.width//2,8); a=np.array(m)
    e=tex.encode(a,darc.F[fm]); ft=bytearray(c[-0x28:]); i=ft.find(b'imag'); struct.pack_into('<HH',ft,i+8,320,60); struct.pack_into('<I',ft,len(ft)-4,len(e)); struct.pack_into('<I',ft,12,len(e)+len(ft))
    b=replace(b,'sho_main_title_right.bclim',bytes(e)+bytes(ft))
    k=[n for n in D if n.endswith('.bclyt')][0]; o,z=D[k]; p=b.find(b'sho_main_title_r\0',o,o+z) if b.find(b'sho_main_title_r\0',o,o+z)>=0 else b.find(b'pic1\0',o); 
    p=o
    while p<o+z:
        q=b.find(b'pic1',p,o+z)
        if q<0: raise SystemExit('창 없음')
        if b[q+12:q+28]==b'sho_main_title_r': break
        p=q+4
    y,=struct.unpack_from('<f',b,q+40); H,=struct.unpack_from('<f',b,q+72); assert abs(y+105)<.1 and H==20,(y,H)
    struct.pack_into('<f',b,q+40,-85.0); struct.pack_into('<f',b,q+72,60.0); save('sho_main_title_up',b)
if __name__=='__main__': title(); others(); tactics()
