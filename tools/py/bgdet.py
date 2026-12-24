"""배경 속 라벨 자동 검출: 색 갈래별 글자 덩어리 상자"""
import sys;sys.path.insert(0,'scripts')
import bgi,numpy as np,cv2
from PIL import Image,ImageDraw
def det(a,gap=7):
    v=a[...,:3].astype(int); r,g,b=v[...,0],v[...,1],v[...,2]
    M={'y':(r>165)&(g>135)&(b<150)&(r-b>60)&(g-b>35),'w':(v.min(2)>165)}
    loc=cv2.blur(v.mean(2).astype(np.float32),(25,25)); R=[]
    for k,m in M.items():
        m=m&(loc<150)
        # 글자 덩어리: 가로로 이어 붙이기
        c=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,gap*2+1),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(c)
        for i in range(1,n):
            x,y,w,h,_a=st[i]; q=m[y:y+h,x:x+w]&(lab[y:y+h,x:x+w]==i); A=q.sum()
            if 8<=h<=34 and w>=8 and A>=22 and .12<A/(w*h)<.75: R.append((k,x,y,x+w,y+h))
    R.sort(key=lambda t:(round((t[2]+t[4])/2/8),t[1])); return R
SKIP=[0,1,2,3,4,5,7,16,18,19,25,26,27,28,29,30,37,38,39,43,44,46,47,53,54,55,56,57,58,62,63,64,70,72,73,94,95]
if __name__=='__main__':
    B=bgi.BG('GrpBG'); ix=[i for i in range(103) if i not in SKIP]; import pickle
    D={i:det(B.get(i)[:240,:400]) for i in ix}; pickle.dump(D,open('_view/det.pkl','wb')); L=[]
    for i in ix:
        m=Image.fromarray(B.get(i)[:240,:400]).convert('RGB'); w=m.width if m.crop((330,0,400,240)).getextrema()!=((0,0),(0,0),(0,0)) else 320; m=m.crop((0,0,w,240)).resize((w*7//4,420),Image.LANCZOS); d=ImageDraw.Draw(m)
        for k,(c,x0,y0,x1,y1) in enumerate(D[i]): d.rectangle((x0*1.75-1,y0*1.75-1,x1*1.75,y1*1.75),outline='red' if c=='y' else 'cyan'); d.text((x0*1.75,y0*1.75-11),str(k),fill='lime',stroke_width=1,stroke_fill='black')
        d.text((300,2),f'#{i}',fill='yellow',stroke_width=2,stroke_fill='red'); L.append(m)
    for s in range(0,len(L),12):
        S=Image.new('RGB',(2100,4*422)); 
        for k,m in enumerate(L[s:s+12]): S.paste(m,(k%3*702,k//3*422))
        S.save(f'_view/d{s//12}.png')
    print(len(L))
