"""이름 입력 자판을 한글로: 50음 칸 = 자음 묶음 x 모음 묶음, 독음도 같은 방식으로 고른다"""
import struct,ko
CHO=['ㄱㄲㅋ','ㄴ','ㄷㄸㅌ','ㄹ','ㅁ','ㅂㅃㅍ','ㅅㅆ','ㅇ','ㅈㅉㅊ','ㅎ']; J='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
V5=[range(0,4),range(4,8),range(8,13),range(13,18),range(18,21)]; V3=[range(0,8),range(8,18),range(18,21)]
# (칸 번호, 자음 묶음, 모음 묶음, 라벨)
CELL=[]
for r in range(5):
    for c in range(5): CELL.append((r*10+c,CHO[r],V5[c]))
    if r in(2,4):
        for c,v in zip((5,7,9) if r==2 else (5,6,7),V3): CELL.append((r*10+c,CHO[5+r],v))
    else:
        for c in range(5): CELL.append((r*10+5+c,CHO[5+r],V5[c]))
def cho(c): n=ord(c)-0xac00; return J[n//588],n%588//28
def key(c,js,vs): j,v=cho(c); return j in js and v in vs
LABEL={i:chr(0xac00+J.index(js[0])*588+vs[0]*28) for i,js,vs in CELL}
def patch(c,E):
    from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
    ks=Ks(KS_ARCH_ARM,KS_MODE_ARM); o=lambda a:a-0x100000
    def put(a,s): x=bytes(ks.asm(s,a)[0]); assert len(x)==4; c[o(a):o(a)+4]=x
    def w(a): return struct.unpack_from('<I',c,o(a))[0]
    # 후보 글자 줄: 한 줄 11자
    P,PE=0x2f8398,0x2fa060; TAB=0x30abf0; CNT=0x2d6738
    sym=[bytes(c[o(v):c.index(0,o(v))]) for v in struct.unpack_from('<35I',c,o(TAB+48*148))]
    # 기호 칸: 원본 기호·숫자·영문 줄 가운데 한글판에 글리프가 남은 글자만
    drop=ko.glyphs()[1]; has=lambda b:len(b)==2 and (v:=int.from_bytes(b,'big'))-0x8100<len(ko.T0) and ko.T0[v-0x8100]!=0xffff and v not in ko.C2H and v not in drop and v<0x889f
    S=[s[i:i+2] for s in sym for i in range(0,len(s),2)]; S=[s for s in dict.fromkeys(S) if has(s)]
    c[o(P):o(PE)]=bytes(PE-P); c[o(TAB):o(TAB)+49*148]=bytes(49*148); p=P; tot=0
    ent=[(i,[E.one(h) for h in sorted((h for h in ko.HANGUL if key(h,js,vs)),key=lambda h:(js.index(cho(h)[0]),h))]) for i,js,vs in CELL]+[(48,S)]
    c[o(CNT):o(CNT)+50]=bytes(50)
    for i,g in ent:
        tot+=len(g); n=-(-len(g)//11); assert 0<n<=37,(i,n); c[o(CNT)+i]=n
        for k in range(n):
            s=b''.join(g[k*11:k*11+11])+b'\0'; assert p+len(s)<=PE,hex(p); c[o(p):o(p)+len(s)]=s; struct.pack_into('<I',c,o(TAB)+148*i+4*k,p); p+=len(s)
    assert tot-len(S)==len(ko.HANGUL),(tot,len(S)); print('자판 후보',tot,'자, 남은 자리',PE-p)
    # 적성 등급 'Ｂ'는 원본 후보 줄의 꼬리를 같이 쓰므로 자리를 새로 준다
    assert w(0x2cfdfc)==0x2f88c7; c[o(p):o(p)+3]=b'\x82\x61\0'; struct.pack_into('<I',c,o(0x2cfdfc),p); p+=3
    # 독음(모드 2·3)도 성명처럼 두 단계로 고른다
    for a in(0x14aedc,0x1b4d78,0x1b4da8,0x1b4fdc,0x1b5130,0x1c51bc,0x1d1fe4,0x1e1318,0x25c0b8,0x25c25c,0x25c7dc,0x25c99c,0x25d268,0x25d3b0,0x25d890):
        x,y=w(a),w(a+4); assert x&0xfff0ffff==0xe3500002 and y&0xfff0ffff==0x13500003,hex(a); c[o(a)]=0xfd; c[o(a+4)]=0xfe
    for a,old,new in((0x1b4f00,0x1b4f80,0x1b4f18),(0x1d23f0,0x1d2470,0x1d2408),(0x1f03bc,0x1f03e8,0x1f03d4)):
        for k in(2,3): assert w(a+4+4*k)==old; struct.pack_into('<I',c,o(a+4+4*k),new)
    assert w(0x14aca4)&0xfff==0xe; put(0x14aca4,'moveq r2,#103')
    for k,s in enumerate(('ldr r1,[r4,#0x8c]','cmp r1,#0','movne r2,#10','moveq r2,#9','bic r3,r0,#1','cmp r3,#2','addeq r2,r2,#94','cmp r1,#0','cmp r0,#4')): put(0x1b4c4c+4*k,s)
