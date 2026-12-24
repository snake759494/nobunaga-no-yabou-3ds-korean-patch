"""자판·색인 배경과 강조 글자를 한글로. bgspec.py 와 imspec.py 다음에 돌린다"""
import sys,os,struct;sys.path.insert(0,'scripts')
import numpy as np,bgi,im,txt,kbd1
from PIL import Image
G=dict(kbd1.LABEL); KANA='아이우에오하히후헤호가기구게고마미무메모사시스세소야 유 요다지쓰데도라리루레로나니누네노와오응'
A={i:t for i,t in enumerate(KANA) if t!=' '}
def cell(i): r,c=divmod(i,10); return (0x14+26*c if c<5 else 0x2a+26*c),50+26*r
class B2(bgi.BG):
    def __init__(s,n):
        super().__init__(n); q=f'_out/romfs/bg/{n}.dat'; s.b=bytearray(open(q,'rb').read())
def paint(B,n,L,last,gray=()):
    a=B.get(n); src=[a[y+2:y+24,x+2:x+24,:3].astype(float) for x,y in(cell(26),cell(28))]; tile=(src[0]+src[1])/2; bm=tile.mean((0,1)); out=a.copy()
    ed=lambda x,y:np.concatenate([a[y+2:y+24,x+2:x+24,:3][[0,-1]].reshape(-1,3),a[y+2:y+24,x+2:x+24,:3][:,[0,-1]].reshape(-1,3)]).astype(float)
    te=np.median(np.concatenate([ed(*cell(26)),ed(*cell(28))]),0)
    def wipe(x,y): out[y+2:y+24,x+2:x+24,:3]=np.clip(tile+np.median(ed(x,y),0)-te,0,255)
    for i in range(50):
        if i in(26,28): continue
        wipe(*cell(i))
    x,y=cell(48); out[y+2:y+24,x+22:x+30,:3]=out[y+2:y+24,x+14:x+22,:3]
    m=Image.fromarray(out)
    def put(t,cx,cy,sz,g=False,w=None):
        f=[(150,155,150)] *2 if g else [(250,250,250),(205,205,205)]; f=f if len(f)>1 else f[0]
        r=txt.render(t,sz,maxw=w,stroke=.9,fill=f,line=(40,48,40)); txt.over(m,r,round(cx-r.width/2),round(cy-r.height/2))
    for i,t in L.items(): x,y=cell(i); put(t,x+13,y+13,18,i in gray)
    x,y=cell(48); put(last,x+26,y+13,17 if len(last)<3 else 13.5,w=48)
    B.put(n,np.array(m)); return np.array(m)
def sprites(n,first,L,last):
    F=im.F('obj/'+n+'.g1t'); F.b=bytearray(open('_out/romfs/obj/'+n+'.g1t','rb').read()); order=[i for i in(*[r*10+c for r in range(5) for c in range(5)],*[r*10+c for r in range(5) for c in range(5,10)]) if i not in(26,28,48,49)]
    order=sorted(order,key=lambda i:(i%10>=5,i)); T=[L.get(i) for i in order]+[last]
    for k,t in enumerate(T):
        a=F.get(first+k); o=Image.new('RGBA',(a.shape[1],a.shape[0]))
        if t:
            r=txt.render(t,18 if len(t)==1 else 17 if len(t)<3 else 13.5,maxw=None if len(t)==1 else 48,stroke=1.6,fill=[(255,255,255),(255,255,235)],line=(190,125,10)); cx=13 if len(t)==1 else 26; txt.over(o,r,round(cx-r.width/2),round(13-r.height/2))
        F.put(first+k,np.array(o))
    F.save()
if __name__=='__main__':
    B=B2('GrpBG'); 
    for n in(9,65): paint(B,n,G,'기호')
    paint(B,59,A,'전체 무장',gray=(13,35,38,46,47))
    # 독음용 배경 두 장은 목록 끝에 새 번호 103(자판)·104(후보)로 덧붙인다(86·87은 튜토리얼 6·7장이 쓴다)
    assert len(B.I)==103; B.b=B.b[:B.I[-1][1]+393264]
    for s,d in((9,103),(10,104)):
        z,o=B.I[s]; B.I.append((z,len(B.b))); B.b+=B.b[o:o+z]+bytes(-z%16); a=B.get(s); a[21:48]=B.get(14)[21:48]; B.put(d,a)
    i=open('romfs/bg/GrpBGInfo.dat','rb').read(); assert len(i)>=4+8*103
    open('_out/romfs/bg/GrpBGInfo.dat','wb').write(struct.pack('<I',105)+b''.join(struct.pack('<II',*e) for e in B.I)+i[4+8*103:])
    open('_out/romfs/bg/GrpBG.dat','wb').write(B.b)
    sprites('ShinbuShita',65,G,'기호'); sprites('ShoOptShita',6,A,'전체 무장')
    S=Image.new('RGB',(960,480))
    for k,n in enumerate((9,65,59,103,104)): S.paste(Image.fromarray(B.get(n)).convert('RGB').crop((0,0,320,240)),(k%3*320,k//3*240))
    S.save('_view/kb.png')
