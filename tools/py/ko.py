# 한글 코드표·인코더·후킹 코드
import struct,re,json
CODE='code_dec.bin'; TB=0x2c9000; TBO=0x1c9000
_d=open(CODE,'rb').read()
T0=list(struct.unpack_from('<%dH'%(0x2f00),_d,TBO))
HANGUL=[]
for a in range(0xb0,0xc9):
    for b in range(0xa1,0xff): HANGUL.append(bytes([a,b]).decode('euc-kr'))
EXTRA='슌햣'
for c in EXTRA:
    if c not in HANGUL: HANGUL.append(c)
HANGUL.sort()
CODES=[]
for h in range(0x81,0xa0):
    for l in range(0x40,0xfd):
        if l in(0x7f,0x5c,0x7c): continue
        c=h<<8|l
        if T0[c-0x8100]==0xffff: CODES.append(c)
CODES=CODES[-len(HANGUL):]
H2C=dict(zip(HANGUL,CODES)); C2H={v:k for k,v in H2C.items()}
PART={'은(는)':0,'이(가)':1,'을(를)':2,'과(와)':3,'(으)로':4,'(이)':5,'아(야)':6}
PREP=re.compile('|'.join(map(re.escape,PART)))
PT=[('은','는'),('이','가'),('을','를'),('과','와'),('으',None),('이',None),('아','야')]
NT=2048
def tcode(i): return (0xe0+i//188)<<8|TR[i%188]
TR=[l for l in range(0x40,0xfd) if l!=0x7f]  # 188
TR=[l for l in TR if l not in(0x5c,0x7c)]    # 186
def tcode(i): return (0xe0+i//186)<<8|TR[i%186]
NT=2040 if False else 10*186      # e0~e9
class Enc:
    def __init__(s): s.tok={}     # (a,b) -> 번호
    def one(s,c):
        if c in H2C: return struct.pack('>H',H2C[c])
        if c=='～': c='〜'
        if c in 'ㆍ·': c='・'
        if c=='—': c='―'
        if c=='…': return b'\x81\x63'
        if c=='〜': return b'\x81\x60'
        if c=='“': return b'\x81\x75'
        if c=='”': return b'\x81\x76'
        b=c.encode('cp932')
        if len(b)==2:
            v=b[0]<<8|b[1]
            if v>=0x889f: raise ValueError('한자 '+c)
        return b
    def units(s,t):
        out=[];i=0
        while i<len(t):
            m=PREP.match(t,i)
            if m: out.append(('p',PART[m.group()]));i=m.end()-(m.group()=='(으)로')   # '로'는 글자로 남긴다
            else: out.append(('c',t[i]));i+=1
        return out
    def enc(s,t,mx=None):
        u=s.units(t)
        def bl(x): return len(s.one(x[1])) if x[0]=='c' else 2
        n=sum(map(bl,u))
        if mx is not None and n>mx:
            # 이음절 압축: 이미 있는 토큰 우선
            while n>mx:
                cand=[i for i in range(len(u)-1) if u[i][0]==u[i+1][0]=='c' and bl(u[i])==bl(u[i+1])==2]
                if not cand: raise OverflowError(f'{t!r} {n}>{mx}')
                i=next((i for i in cand if (u[i][1],u[i+1][1]) in s.tok),cand[0])
                k=(u[i][1],u[i+1][1])
                if k not in s.tok:
                    s.tok[k]=len(s.tok)+8
                    if s.tok[k]>=NT: raise OverflowError('토큰 부족')
                u[i:i+2]=[('t',s.tok[k])]; n-=2
        return b''.join(s.one(x[1]) if x[0]=='c' else struct.pack('>H',tcode(x[1])) for x in u)
def final(c):
    if not c or not('가'<=c<='힣'): return 0
    f=(ord(c)-0xac00)%28
    return 0 if f==0 else (3 if f==8 else 1)   # bit0 받침, bit1 ㄹ
BSS=0x37e000; MSGB=BSS; STRB=BSS+0x10000; BSSADD=0x390000-0x37db44
def glyphs():
    """한글 → 글리프 칸. 위쪽 빈 칸, 이어서 한자 칸 재사용"""
    free=list(range(3562,73*73-0xa0))
    ks=sorted({v for k,v in enumerate(T0) if v!=0xffff and k>=0x79f},reverse=True)
    need=len(HANGUL)-len(free)
    return dict(zip(HANGUL,free+ks[:need])),set(ks[:need])
def table(code,enc):
    g,dead=glyphs()
    t=[0xffff if v in dead and k>=0x79f else v for k,v in enumerate(T0)]
    for k in range(0x1f00,0x2f00): t[k]=0xffff
    for c,v in g.items():
        f=final(c); t[H2C[c]-0x8100]=v|0x2000|(0x4000 if f&1 else 0)|(0x8000 if f&2 else 0)
    ent={}
    for i,(a,b) in enumerate(PT): ent[i]=(H2C[a],H2C[b] if b else 0)
    for (a,b),i in enc.tok.items():
        x,y=enc.one(a),enc.one(b); ent[i]=(x[0]<<8|x[1],y[0]<<8|y[1])
    for i,(a,b) in ent.items():
        c=tcode(i); k=((c>>8)-0xe0)*192+(c&255)-0x40
        t[0x1f00+k*2]=a; t[0x1f01+k*2]=b
    struct.pack_into('<%dH'%0x2f00,code,TBO,*t)
ASM='''
hook:
 mov r6,r2
 cmp r2,#0
 bxeq lr
 push {r0,r3,r4,r5,r7,r8,r9,lr}
 mov r4,r2
 ldr r5,=%#x
 mov r6,r5
 ldr r8,=%#x
 ldr r9,=0x1fe0
 add r9,r9,r5
 mov r7,#0
loop:
 ldrb r0,[r4],#1
 cmp r0,#0
 beq done
 cmp r5,r9
 bhs done
 cmp r0,#0x1b
 beq esc
 lsr r1,r0,#4
 cmp r1,#8
 cmpne r1,#9
 cmpne r1,#14
 cmpne r1,#15
 beq two
 strb r0,[r5],#1
 sub r1,r0,#0x30
 cmp r1,#9
 bhi loop
 ldr r2,=0x1cb
 lsr r2,r2,r1
 and r7,r2,#1
 ldr r2,=0x182
 lsr r2,r2,r1
 and r2,r2,#1
 orr r7,r7,r2,lsl #1
 b loop
esc:
 strb r0,[r5],#1
 ldrb r0,[r4]
 cmp r0,#0
 beq done
 strb r0,[r5],#1
 add r4,r4,#1
 cmp r0,#0x43
 bne loop
 ldrb r0,[r4]
 cmp r0,#0
 beq done
 strb r0,[r5],#1
 add r4,r4,#1
 b loop
two:
 ldrb r1,[r4],#1
 cmp r1,#0
 beq done
 orr r1,r1,r0,lsl #8
 cmp r1,#0xe000
 bhs token
 bl emit
 b loop
token:
 and r2,r1,#0xff
 sub r2,r2,#0x40
 sub r0,r0,#0xe0
 add r0,r0,r0,lsl #1
 add r2,r2,r0,lsl #6
 ldr r0,=0x3e00
 add r0,r0,r8
 add r0,r0,r2,lsl #2
 cmp r2,#8
 blo part
 ldrh r1,[r0]
 ldrh r3,[r0,#2]
 bl emit
 mov r1,r3
 bl emit
 b loop
part:
 tst r7,#1
 ldrhne r1,[r0]
 ldrheq r1,[r0,#2]
 cmp r2,#4
 bne p2
 tst r7,#2
 movne r1,#0
p2:
 cmp r1,#0
 beq loop
 bl emit
 b loop
emit:
 lsr r0,r1,#8
 strb r0,[r5],#1
 strb r1,[r5],#1
 sub r0,r1,#0x8100
 cmp r0,#0x1f00
 bxhs lr
 lsl r0,r0,#1
 ldrh r0,[r8,r0]
 tst r0,#0x2000
 bxeq lr
 cmp r0,#0xff00
 bxhs lr
 lsr r7,r0,#14
 bx lr
done:
 mov r0,#0
 strb r0,[r5]
 pop {r0,r3,r4,r5,r7,r8,r9,pc}
mask:
 bic r0,r0,#0xe000
 add r0,r0,#0xa0
 b #0x1cfdd0
entry:
 push {r4,r9,r10,lr}
 bl hook
 mov r5,r6
 ldrsh r7,[r4,#0x18]
 ldrsh r8,[r4,#0x1a]
 mov r9,#14
 cmp r8,#240
 bne tst
 ldrh r0,[r4,#0x14]
 ldrh r1,[r4,#0x16]
 orr r0,r0,r1,lsl #9
 and r1,r7,#0x10
 orr r0,r0,r1,lsl #14
 ldr r2,=0x2fdf78
tl:
 ldr r1,[r2],#4
 cmp r1,#0
 beq tst
 eor r3,r1,r0
 lsls r3,r3,#8
 lsreq r7,r1,#24
 moveq r8,#14
 bne tl
 cmp r7,#92
 bne tst
 cmp r5,#0
 beq tst
 mov r0,r5
ev:
 ldrb r1,[r0],#1
 cmp r1,#0
 bne ev
 ldrb r1,[r0,#-4]
 cmp r1,#0x20
 moveq r7,#74
 ldrb r1,[r0,#-3]
 cmp r1,#RYHI
 ldrbeq r1,[r0,#-2]
 cmpeq r1,#RYLO
 moveq r7,#74
tst:
 cmp r7,#0
 cmpne r8,#0
 cmpne r5,#0
 beq fin
 mov r10,#0
 bl #0x1d2118
fin:
 ldr r0,=0x38fff0
 strb r9,[r0]
 mov r0,#0
 pop {r4,r9,r10,pc}
scale:
 ldr ip,=0x38fff0
 ldrb ip,[ip]
 cmp r8,#14
 moveq r8,ip
 cmp r8,#7
 lsreq r8,ip,#1
 ldrsh r3,[r4,#0x18]
 bx lr
 .ltorg
'''

HK=0x2c8d18
# 위치별 최대 폭: (화면 폭, x, y, 폭)  기본 크기(화면 전체)로 그리는 글 가운데 옆 칸과 겹치는 것
LIMIT=[]
def limits(code):
    import limits as L; o=0x1fdf78
    assert len(L.T)<34 and not any(code[o:0x1fe000])
    for sw,x,y,w in L.T: struct.pack_into('<I',code,o,w<<24|(sw&16)<<14|y<<9|x); o+=4
# 줄바꿈·폭 재기: 낱말 단위로 줄을 바꾸고, 칸 높이를 넘으면 글자 폭을 14→8로 줄인다
# r5 글, r7 칸 폭, r8 칸 높이, r9 글자 폭(입출력). 쓰지 않게 된 독음판 그리기 코드(0x1d2118~0x1d21d0) 자리
WRAP="""
try:
 mov r1,r5
 mov r2,#0
 mov r3,#14
nol:
 mov r4,#0
ch:
 ldrb r0,[r1],#1
 cmp r0,#0
 beq endl
 cmp r0,#0x1b
 addeq r1,r1,#2
 beq ch
 cmp r0,#0xa
 bne nl
 cmp r8,#14
 moveq r0,#0x20
 strbeq r0,[r1,#-1]
 movne r2,#0
 addne r3,r3,#16
 bne nol
nl:
 cmp r0,#0x20
 subeq r4,r1,#1
 addeq ip,r2,r9,lsr #1
 cmp r0,#0x80
 addhs r1,r1,#1
 movhs r0,r9
 lsrlo r0,r9,#1
 add r2,r2,r0
 cmp r2,r7
 ble ch
 add r3,r3,#16
 cmp r4,#0
 moveq r2,r0
 beq ch
 sub r2,r2,ip
 cmp r10,#0
 movne r0,#0xa
 strbne r0,[r4]
 b nol
endl:
 cmp r3,r8
 bgt sh
 eors r10,r10,#1
 bne try
 bx lr
sh:
 cmp r9,#8
 subgt r9,r9,#1
 bgt try
 bx lr
"""
def hook(code):
    from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
    ks=Ks(KS_ARCH_ARM,KS_MODE_ARM); lits=[]
    def f(m):
        v=int(m.group(2),0)
        if v not in lits: lits.append(v)
        return f'ldr {m.group(1)},lit{lits.index(v)}'
    src=re.sub(r'ldr (\w+),=(\w+)',f,(ASM%(STRB,TB)).replace('RYHI',str(CODES[HANGUL.index('령')]>>8)).replace('RYLO',str(CODES[HANGUL.index('령')]&255))).replace(' .ltorg','\n'.join(f'lit{i}:\n .word {v}' for i,v in enumerate(lits))+'\n b mask\n b entry\n b scale')
    b=bytes(ks.asm(src,HK)[0]); assert len(b)<=0x2c9000-HK,len(b)
    assert not any(code[HK-0x100000:0x1c9000]),'빈 자리 아님'
    code[HK-0x100000:HK-0x100000+len(b)]=b; J=HK+len(b)-12
    def put(a,s,was=None):
        if was is not None: assert struct.unpack_from('<I',code,a-0x100000)[0]==was,hex(a)
        x=bytes(ks.asm(s,a)[0]); assert len(x)==4; code[a-0x100000:a-0x100000+4]=x
    put(0x1cfdcc,f'b #{J:#x}',0xe28000a0)          # 글리프 번호의 받침 표시 비트 제거
    put(0x14f95c,f'bl #{J+4:#x}',0xe1a05002)       # 문자열 설정: 조사·토큰 풀기
    put(0x14fb18,f'bl #{J+8:#x}',0xe1d431f8)       # 칸을 넘치는 글은 글자 폭을 줄인다
    # 글자 지우기: 글이 상자를 넘쳐도 시작점이 상자 안이면 지운다(원본은 글 끝까지 들어와야 지움)
    for a_,x_ in((0x14cea4,'cmp r3,r2'),(0x14cea8,'ldrhi r8,[sp,#8]'),(0x14ceac,'cmphi r8,r1'),(0x14ceb0,'movhi r1,#0'),(0x14ceb4,'strhi r1,[r0,#0x3c]'),(0x14ceb8,'bhi #0x14cf3c')): put(a_,x_)
    put(0x14fc88,'mov r0,r8',0xe1da00b8); put(0x14fc8c,'nop',0x01a000a0)
    w=bytes(ks.asm(WRAP,0x1d2118)[0]); print('줄바꿈',len(w)); assert len(w)<=0xb8,len(w)
    code[0xd2118:0xd2118+len(w)]=w
    limits(code)
    # 섹션 문장 버퍼(16KB)를 새 BSS(64KB)로
    for a,w in((0x16c3e4,0x32860a02),(0x16c408,0xe2861a02),(0x1c01dc,0x12861a02),(0x1c0200,0xe2860a02)):
        assert struct.unpack_from('<I',code,a-0x100000)[0]==w; struct.pack_into('<I',code,a-0x100000,w&~0xfff|0xbd7)
    # 성과 이름 사이 공백
    for a in(0x2d1554,0x2d6380,0x2d6bcc,0x266e38,0x2aab2c,0x178750):
        o=a-0x100000; assert code[o:o+5]==b'%s%s\0' and code[o+5:o+8] in(bytes(3),b'\xff'*3),hex(a); code[o:o+6]=b'%s %s\0'
    return len(b)
def exheader(h):
    h=bytearray(h); v,=struct.unpack_from('<I',h,0x3c); struct.pack_into('<I',h,0x3c,v+BSSADD); return bytes(h)
if __name__=='__main__':
    c=bytearray(_d); print('훅 크기',hook(c)); g,d=glyphs(); print(len(HANGUL),len(g),len(d),hex(CODES[0]),hex(CODES[-1]))
