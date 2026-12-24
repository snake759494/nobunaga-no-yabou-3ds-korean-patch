"""이미지 글자 다시 그리기 엔진"""
import sys,os;sys.path.insert(0,'scripts')
import numpy as np,cv2,g1t,dumpg,tex,txt
cv2.setNumThreads(1)
from PIL import Image,ImageFilter
class F:
    def __init__(s,p): s.p=p; s.b=bytearray(open('romfs/'+p,'rb').read()); s.t=g1t.load(bytes(s.b)); s.done={}
    def get(s,i): return np.ascontiguousarray(dumpg.dec(bytes(s.b),s.t[i])[::-1]).astype(np.uint8)
    def put(s,i,a):
        o,f,w,h,hd=s.t[i]; e=tex.encode(np.ascontiguousarray(a[::-1]),dumpg.FM[f]); s.b[o+8:o+8+len(e)]=e; s.done[i]=a
    def save(s):
        q='_out/romfs/'+s.p; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(s.b)
K3=np.ones((3,3),np.uint8)
def ink(a,box):
    """box 안의 밝은 글자(채움) 마스크와 행별 바탕 밝기"""
    x0,y0,x1,y1=box; q=a[y0:y1,x0:x1]; l=q[...,:3].astype(int).mean(2); op=q[...,3]>100
    if op.mean()<.6 or (q[...,3]<20).mean()>.12: return op&(l>=np.percentile(l[op],55) if op.any() else op),None,op
    m=np.array([np.percentile(r,40) for r in l]); return (l>m[:,None]+max(28,.33*(l.max()-np.median(m)))),m,op
def bb(m):
    y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]; return x[0],y[0],x[-1]+1,y[-1]+1
def noedge(B):
    # 상자 가장자리에 붙은 테두리 줄은 글자가 아니다
    k,lab,st,_=cv2.connectedComponentsWithStats(B.astype(np.uint8),connectivity=8); h,w=B.shape
    for i in range(1,k):
        x,y,ww,hh,_a=st[i]
        if (x==0 or x+ww==w) and ww<=3 or (y==0 or y+hh==h) and hh<=2: B=B&(lab!=i)
    return B
def despeck(B,n=3):
    k,lab,st,_=cv2.connectedComponentsWithStats(B.astype(np.uint8),connectivity=8)
    for i in range(1,k):
        if st[i,4]<n: B=B&(lab!=i)
    return B
def third(q,m,n=3):
    f=[]; ys=np.where(m.any(1))[0]; l=q[...,:3].astype(int).mean(2)
    for r in np.array_split(ys,n):
        g=m[r]; v=l[r][g]; th=np.percentile(v,70); f.append(np.median(q[r][g&(l[r]>=th)][:,:3],0))
    return f
def rowbg(q):
    # 행마다 가장 채도 높은 색 = 바탕(글자는 흰색, 그늘은 어두워 채도가 낮다). 회색 단추는 밝기 중간값
    v=q[...,:3].astype(float); sat=v.max(2)-v.min(2); R=[]
    for y in range(len(v)):
        if sat[y].max()>35: g=sat[y]>=np.percentile(sat[y],85)
        else: l=v[y].mean(1); g=abs(l-np.percentile(l,45))<4
        R.append(np.median(v[y][g],0))
    return np.array(R)
def redraw(a,text,box,font=None,st=1.0,mode='row',w=None,h=None,align='c',fill=None,line=None,hs=1.05,minh=None,dy=0,keep=False,vs=1,bg=None,cen=0,grow=1,rx=0):
    """a(H,W,4) 의 box 안 글자를 지우고 text 를 같은 자리·높이·색으로 그린다. text 의 | 는 줄바꿈"""
    font=font or txt.HB; x0,y0,x1,y1=box; B,m,op=ink(a,box); q=a[y0:y1,x0:x1]
    if m is None:   # 투명 바탕
        X0,Y0,X1,Y1=bb(op); fl=fill or third(q,B); l=q[...,:3].astype(int).mean(2); d=op&(q[...,3]>200)&(l<=np.percentile(l[op],12)); d=d if d.sum()>4 else op&(l<=np.percentile(l[op],12)); ln=line if line is not None else np.median(q[d][:,:3],0)
        q[:]=0
    else:
        B=despeck(noedge(B)); l=q[...,:3].astype(int).mean(2); near=cv2.dilate(B.astype(np.uint8),K3,iterations=3)>0; D=near&(l<m[:,None]-12)&~B
        T=B|D; X0,Y0,X1,Y1=bb(B); X0-=1;Y0-=1;X1+=1;Y1+=1
        fl=fill or third(q,B); ln=line if line is not None else (np.median(q[D][:,:3],0)*.8 if D.sum()>20 else np.array([0,0,0]))
        M=cv2.dilate(T.astype(np.uint8),K3,iterations=grow)>0
        if bg is not None:
            q[:]=bg[y0:y1,x0:x1]
        elif not keep:
            if mode=='flat':      # 가로로 고른 바탕: 글자 상자 전체를 양옆 색으로 채운다
                xa,xb=max(0,X0-2),min(q.shape[1],X1+3); L_=q[:,max(0,xa-1):xa+1,:3].astype(float).mean(1) if xa>0 else None; R_=q[:,xb-1:xb+1,:3].astype(float).mean(1) if xb<q.shape[1] else None
                L_=R_ if L_ is None else L_; R_=L_ if R_ is None else R_
                if L_ is None: L_=R_=rowbg(q)
                u=np.linspace(0,1,xb-xa)[None,:,None]; q[:,xa:xb,:3]=L_[:,None]*(1-u)+R_[:,None]*u
            elif mode=='row':
                for y in range(M.shape[0]):
                    g=~M[y]; xs=np.where(g)[0]
                    if len(xs)<2: continue
                    for k in range(3): q[y,M[y],k]=np.interp(np.where(M[y])[0],xs,q[y,g,k])
            else:
                rgb=cv2.inpaint(np.ascontiguousarray(q[...,:3]),(cv2.dilate(M.astype(np.uint8),K3)),4,cv2.INPAINT_TELEA); q[...,:3]=rgb
    if cen: X0,Y0,X1,Y1=0,0,x1-x0,y1-y0
    L=text.split('|'); H=(h or (Y1-Y0)); W=w or (x1-x0-2); n=len(L)
    im=Image.fromarray(a); hh=H/n
    for i,t in enumerate(L):
        r=txt.fit(t,W,max(int(round(hh)),6),font=font,hs=hs,stroke=st,fill=[tuple(c) for c in fl] if not isinstance(fl,tuple) else fl,line=tuple(ln),ref='한글' if n==1 else '한글')
        if vs!=1: r=r.resize((r.width,max(1,round(r.height*vs))),Image.LANCZOS)
        cx=(X0+X1)/2 if align=='c' else None
        x=round(x0+cx-r.width/2) if align=='c' else x0+X0 if align=='l' else x0+X1-r.width
        x=max(x0,min(x,x1+rx-r.width)); y=round(y0+Y0+(Y1-Y0-H)/2+hh*i+(hh-r.height)/2)+dy
        txt.over(im,r,x,max(0,min(y,a.shape[0]-r.height)))
    a[:]=np.array(im)
def art(a,text,box,thr=185,sat=70,grow=2,font=None,st=1.4,fill=(255,255,255),line=(20,20,30),W=None,H=None,hs=1.0,erase=True,dy=0,sp=None):
    """그림 위에 얹힌 글자: 밝고 흐린 색을 글자로 보고 주변을 메운 뒤 다시 쓴다"""
    x0,y0,x1,y1=box; q=a[y0:y1,x0:x1]; v=q[...,:3].astype(int); B=(v.min(2)>thr)&(v.max(2)-v.min(2)<sat)&(q[...,3]>120)
    if erase:
        M=cv2.dilate(B.astype(np.uint8),K3,iterations=grow)&(q[...,3]>120).astype(np.uint8); q[...,:3]=cv2.inpaint(np.ascontiguousarray(q[...,:3]),M,3,cv2.INPAINT_TELEA)
    im=Image.fromarray(a); L=text.split('|'); W=W or x1-x0; hh=(H or (y1-y0))/len(L)
    for i,t in enumerate(L):
        r=txt.fit(t,W,int(round(hh)),font=font or txt.HB,hs=hs,stroke=st,fill=fill,line=line,ref='한글'); txt.over(im,r,round((x0+x1-r.width)/2),round((y0+y1)/2-hh*len(L)/2+hh*i+(hh-r.height)/2)+dy)
    a[:]=np.array(im)
def alpha_box(a,i=0):
    x0,y0,x1,y1=bb(a[...,3]>60); return x0+i,y0+i,x1-i,y1-i
def icon(a,zones,texts,frac=.70,grow=3,st=1.6,erase=True,fill=None,line=None,thr=None,font=None,ring=None):
    """그림 위 글자: zones 안에서 밝은 글자와 그 외곽선을 메우고 texts[(글,x0,y0,x1,y1)] 를 쓴다"""
    l=a[...,:3].astype(float).mean(2)*(a[...,3]>90); Z=np.zeros(l.shape,bool)
    for x0,y0,x1,y1 in zones: Z[y0:y1,x0:x1]=1
    mx=np.percentile(l[Z],98); B=Z&(l>(thr or mx*frac)); near=(cv2.dilate(B.astype(np.uint8),K3,iterations=2)>0)&~B&(a[...,3]>200)
    if line is None: v=l[near]; line=np.median(a[near][v<=np.percentile(v,40)][:,:3],0)
    if fill is None:
        fs=[]; ys=np.where(B.any(1))[0]
        for r in np.array_split(ys,4): g=B[r]; fs.append(np.median(a[r][g&(l[r]>=np.percentile(l[r][g],60))][:,:3],0))
        fill=np.array(fs)
    fill=np.array(fill,float)
    if erase:
        M=cv2.dilate(B.astype(np.uint8),K3,iterations=grow)
        al=a[...,3].copy(); rgb=cv2.inpaint(np.ascontiguousarray(a[...,:3]),(M|(al<8)).astype(np.uint8),3,cv2.INPAINT_TELEA); na=cv2.inpaint(np.ascontiguousarray(al),M,3,cv2.INPAINT_TELEA)
        m=M>0; a[m,:3]=rgb[m]; a[m,3]=na[m]
        if ring is not None: a[m]=np.where(ring[1][...,None],ring[0],a)[m]
    im=Image.fromarray(a); y0=min(t[2] for t in texts); y1=max(t[4] for t in texts)
    for t,xa,ya,xb,yb in texts:
        f=fill if fill.ndim==1 else np.array([[np.interp((ya+(yb-ya)*u-y0)/max(1,y1-y0),np.linspace(0,1,len(fill)),fill[:,k]) for k in range(3)] for u in(0,.5,1)])
        r=txt.fit(t,xb-xa,yb-ya,font=font or txt.HB,hs=1.0,stroke=st,fill=tuple(f) if f.ndim==1 else [tuple(c) for c in f],line=tuple(line),ref='한글'); txt.over(im,r,max(0,round((xa+xb-r.width)/2)),max(0,round((ya+yb-r.height)/2)))
    a[:]=np.array(im)
def ringpool(P,Z,geo=None):
    """둥근 테두리 복원: 같은 색 아이콘들 P(원본)에서 글자 구역 Z 밖의 화소를 반지름·높이가 비슷한 것끼리 중앙값으로 모은다 → (그림, 쓸 자리)"""
    H,W=P[0].shape[:2]; yy,xx=np.mgrid[:H,:W].astype(float); pts=[]
    for a,z in zip(P,Z):
        c=a[...,:3].astype(int); sat=(c.max(2)-c.min(2)>95)&(a[...,3]>150)&~z; e=np.zeros_like(sat); e[:26]=1; pts.append(np.argwhere(sat&e&(np.hypot(xx-31,yy-31)>22)))
    q=np.concatenate(pts).astype(float); cx,cy,R=geo or (0,0,0)
    for _ in range(0 if geo else 6):   # 원 맞추기(벗어난 점은 빼며 반복)
        A=np.c_[2*q[:,1],2*q[:,0],np.ones(len(q))]; s=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0]; cx,cy=s[:2]; R=np.sqrt(s[2]+cx*cx+cy*cy)
        d=abs(np.hypot(q[:,1]-cx,q[:,0]-cy)-R); q=q[d<=max(1.2,np.percentile(d,90))]
    r=np.hypot(xx-cx,yy-cy); out=np.zeros((H,W,4),np.uint8); V=np.stack(P).astype(float); U=~np.stack(Z)
    use=(r>R-2.2)&(r<R+1.9)
    for y,x in np.argwhere(use):
        m=(abs(r-r[y,x])<.55)&(abs(yy-y)<=9); v=np.concatenate([V[k][m&U[k]] for k in range(len(P))]); 
        if len(v)<4: use[y,x]=0; continue
        out[y,x]=np.median(v,0)
    return out,use,(cx,cy,R)
def pad(m,n):
    """번짐이 잘리지 않게 둘레에 여백"""
    o=Image.new('RGBA',(m.width+2*n,m.height+2*n)); o.paste(m,(n,n)); return o
def stamp(a,t,ins=5,st=1.0):
    """짙은 얼룩 위 금박 글자"""
    l=a[...,:3].astype(int).max(2); op=a[...,3]>200; c=np.median(a[op&(l<np.percentile(l[op],35))][:,:3],0); B=op&(l>150); m=l>c.max()+12
    f=[np.median(a[r][B[r]][:,:3],0) for r in np.array_split(np.where(B.any(1))[0],4)]; x0,y0,x1,y1=bb(op); a[(a[...,3]>0)&m,:3]=c
    im=Image.fromarray(a); r=txt.fit(t,x1-x0-2*ins,int((y1-y0)*.66),stroke=st,fill=[tuple(k) for k in f],line=tuple(c*.6),ref='한글'); txt.over(im,r,(x0+x1-r.width)//2,(y0+y1-r.height)//2); a[:]=np.array(im)
def big(w,h,t,sz,fill,l1,l2,s1=2.2,s2=4.2,maxw=None,x=None,y=None,box=None):
    """두 겹 외곽선 제목 글자를 w×h 투명 그림으로"""
    im=Image.new('RGBA',(w,h)); A=txt.render(t,sz,maxw,stroke=s2,fill=l2,line=l2); 
    k=1 if not maxw else min(1,maxw/max(1,txt.render(t,sz,stroke=s2).width)); C=txt.render(t,sz,None,stroke=s1,fill=fill,line=l1); C=C.resize((round(C.width*k),C.height),Image.LANCZOS)
    X=x if x is not None else (w-A.width)//2; Y=y if y is not None else (h-A.height)//2
    txt.over(im,A,X,Y); txt.over(im,C,X+(A.width-C.width)//2,Y+(A.height-C.height)//2); return np.array(im)
def panel(a,t,b,font,W,xlim=400,st=.7,align='l',ref_h=None,top=False):
    """고른 칸 위 작은 글자: 바로 옆 빈 칸의 색으로 행마다 채우고 다시 쓴다"""
    x0,y0,x1,y1=b; X0,X1=max(0,x0-1),min(xlim,x1+2); Y0,Y1=max(0,y0-2),y1+2; q=a[Y0:Y1,X0:X1]; l=q[...,:3].astype(int).mean(2); g=l>=np.percentile(l,97 if top else 86); f=np.median(q[g][:,:3],0)
    R=None
    for xs in((x1+3,x1+8),(x1+6,x1+11),(x0-4,x0-1)):
        if xs[1]>xlim or xs[0]<0: continue
        s=a[Y0:Y1,xs[0]:xs[1],:3].astype(float)
        if s.std(1).max()<9 and s.mean()>2 and s.mean()<f.mean()-40: R=np.median(s,1); break
    if R is None:
        v=q[...,:3].astype(float)
        if (v.max(2)-v.min(2)).max()>90 and f.min()>150: R=rowbg(q)
        else: R=np.array([np.median(r[r.mean(1)<=np.percentile(r.mean(1),30)],0) for r in v])
    M=cv2.dilate((l>R.mean(1)[:,None]+14).astype(np.uint8),K3,iterations=2)>0; M|=(l<R.mean(1)[:,None]-10); q[M,:3]=np.repeat(R[:,None],q.shape[1],1)[M]
    im=Image.fromarray(a); r=txt.fit(t,W,ref_h or y1-y0+1,font=font,hs=1.0,stroke=st,fill=tuple(f),line=tuple(R.mean(0)*.3),ref='한글')
    x=round((x0+x1-r.width)/2) if align=='c' else x0-1; txt.over(im,r,max(0,min(x,xlim-r.width)),round((y0+y1-r.height)/2)); a[:]=np.array(im)
def strip(a,t,xr,y1=33):
    """붓자국 제목띠의 금색 글자"""
    q=a[1:y1,:xr+8]; v=q[...,:3].astype(int); B=(v[...,0]>85)&(v[...,0]-v[...,2]>22); B[:,xr:]=0; M=cv2.dilate(B.astype(np.uint8),K3,iterations=4)>0; M[:,xr+4:]=0
    L=np.median(q[:,0:3,:3].astype(float),1); R=np.median(q[:,xr+4:xr+8,:3].astype(float),1); bad=abs(R-L).max(1)>45; R[bad]=L[bad]; u=np.linspace(0,1,q.shape[1])[None,:,None]; F=L[:,None]*(1-u)+R[:,None]*u; q[M,:3]=F[M]
    ys=np.where(B.sum(1)>2)[0]+1; h=min(24,ys[-1]-ys[0]+2); im=Image.fromarray(a); r=txt.fit(t,xr-6,h,hs=1.0,stroke=1.3,fill=[(250,232,165),(222,190,95),(178,140,55)],line=(18,18,50),ref='한글'); txt.over(im,r,7,round((ys[0]+ys[-1]-r.height)/2)); a[:]=np.array(im)
