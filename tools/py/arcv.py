import sys;sys.path.insert(0,'scripts')
import darc,glob,os,hashlib,pickle,numpy as np
from PIL import Image,ImageDraw
H={}
for p in sorted(glob.glob('romfs/Layout/*.arc')):
    b=open(p,'rb').read()
    for n,o,z in darc.files(b):
        if n.endswith('.bclim'): H.setdefault(hashlib.md5(b[o:o+z]).hexdigest(),[]).append((os.path.basename(p)[:-4],n.split('/')[-1][:-6],o,z))
L=[]
for h,u in H.items():
    p,n,o,z=u[0]; c=open(f'romfs/Layout/{p}.arc','rb').read()[o:o+z]; a,w,hh,f=darc.clim(c); L.append((p,n,len(u),w,hh,f,a))
print(len(L)); from collections import Counter; print(Counter((x[3],x[4],x[5]) for x in L).most_common(30))
pickle.dump((L,list(H.values())),open('_view/arc.pkl','wb'))
T=[(n,Image.fromarray(np.ascontiguousarray(a))) for p,n,c,w,h,f,a in L]; nm=[f'{x[0][-6:]}:{x[1]} x{x[2]} f{x[5]}' for x in L]
W=1900; pages=[]; x=y=rh=0; S=Image.new('RGB',(W,1500),(70,60,90)); d=ImageDraw.Draw(S)
for (n,m),t in zip(T,nm):
    m.thumbnail((230,130)); g=Image.new('RGB',m.size,(110,100,130)); g.paste(m,(0,0),m); w=max(m.width,120)+3
    if x+w>W: x=0;y+=rh+2;rh=0
    if y+m.height+12>1500: pages.append(S); S=Image.new('RGB',(W,1500),(70,60,90)); d=ImageDraw.Draw(S); x=y=rh=0
    S.paste(g,(x,y+11)); d.text((x,y),t,fill='yellow'); x+=w; rh=max(rh,m.height+12)
pages.append(S)
for i,S in enumerate(pages): S.save(f'_view/ar{i}.png')
print('쪽',len(pages))
