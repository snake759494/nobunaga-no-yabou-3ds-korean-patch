import os
for p in('exefs/icon.icn','romfs/Icon/IconEx.icn'):
    b=bytearray(open(p,'rb').read())
    for i in (0,1,7):
        o=8+i*0x200; t='노부나가의 야망'.encode('utf-16le')
        for a,n in ((0,0x80),(0x80,0x100)): b[o+a:o+a+n]=t+bytes(n-len(t))
        if not any(b[o+0x180:o+0x200]): b[o+0x180:o+0x200]=b[8+0x200+0x180:8+0x400]
    q='_out/'+p; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(b); print(q,len(b))
