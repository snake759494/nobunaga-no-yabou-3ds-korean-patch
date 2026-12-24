import struct
HALF=open('code_dec.bin','rb').read()[0x207b78:][:0x3a]
class P:
    def __init__(s,b,p): s.b=b; s.p=p
    def u(s): v=s.b[s.p]; s.p+=1; return v
    def A(s):
        k=s.u()
        if k==1: s.B()
        elif k==6: s.C()
    def B(s):
        k=s.u()
        if k==7: s.B()
        elif k==0x27: s.C()
        elif k in(0x28,0x29): s.A()
    def C(s):
        k=s.u()
        if 4<=k<=10: s.C()
        elif k==0x17: s.B()
        elif k==0x23: s.A()
    def D(s):
        if s.u()==6: s.B()
    def prim(s):
        c=s.u()
        if c==2:
            v=s.u()
            if v==0: pass
            elif v<=4: s.A()
            elif v<=8: s.B()
            elif v<=12: s.C()
            elif v<=16: s.D()
            elif v in(0x18,0x19):
                while 0x30<=s.b[s.p]<=0x39: s.p+=1
            elif 0x1a<=v<=0x1d or v in(0x1f,0x20): s.p+=4
            return
        if 0x30<=c<=0x39:
            while 0x30<=s.b[s.p]<=0x39: s.p+=1
            return
        raise ValueError(f'prim {c:02x} @{s.p:x}')
    def expr(s):
        s.prim()
        while s.b[s.p]==3: s.p+=2; s.prim()
    def cmp1(s):
        s.expr()
        if s.b[s.p]==4: s.p+=2; s.expr()
    def cond(s):
        s.cmp1()
        while s.b[s.p]==6: s.p+=2; s.cmp1()
def half(c,nxt,kata):
    r=HALF[c-0xa6]; used=1
    if nxt==0xde: r=r+1 if r!=0x45 else 0x94; used=2
    elif nxt==0xdf: r+=2; used=2
    if kata: v=0x8300|r
    else: v=0x8200|((r-(1 if r>=0x80 else 0)+0x5f)&0xff)
    return bytes([v>>8,v&255]).decode('cp932'),used
def tokens(b):
    n=len(b); q=P(b+b'\0'*8,0); b=q.b; out=[]; kata=False; txt=''
    def flush():
        nonlocal txt
        if txt: out.append(('t',txt)); txt=''
    while q.p<n:
        s=q.p; c=q.u()
        if c==5 and b[q.p]==5 and b[q.p+1]==5: q.p+=2; flush(); out.append(('c',b[s:q.p])); kata=False
        elif c==0x1b:
            k=q.u()
            if k==0x4b: kata=True; continue
            if k==0x48: kata=False; continue
            if k in(0x43,0x57): q.u()
            flush(); out.append(('c',b[s:q.p]))
        elif c==1:
            k=q.u()
            if k in(0x43,0x4a): q.p+=2
            elif k==0x49: q.cond()
            elif k==0x53: q.expr()
            flush(); out.append(('c',b[s:q.p]))
        elif c==2: q.p=s; q.expr(); flush(); out.append(('c',b[s:q.p]))
        elif c==0x0a: txt+='\n'; kata=False
        elif c<0x20: flush(); out.append(('c',b[s:q.p])); kata=False
        elif 0xa6<=c<=0xdf: ch,u=half(c,b[q.p],kata); txt+=ch; q.p=s+u; kata=kata
        elif 0x81<=c<=0x9f or 0xe0<=c<=0xfc: d=q.u(); txt+=bytes([c,d]).decode('cp932')
        else: txt+=chr(c) if c<0x80 else bytes([c]).decode('cp932')
    flush(); return out
def sections():
    res=[]
    for i in range(28):
        s=open(f'romfs/msg/msgsec{i:02d}.dat','rb').read(); n,=struct.unpack_from('<H',s,0); res.append((s,struct.unpack_from(f'<{n}H',s,2)))
    return res
def show(tk): return ''.join(x if k=='t' else '{'+x.hex()+'}' for k,x in tk)
if __name__=='__main__':
    import sys,collections
    T=collections.Counter(); err=0; ch=0
    with open('_msg.txt','w',encoding='utf8') as f:
        for si,(b,o) in enumerate(sections()):
            for i,p in enumerate(o):
                e=min([x for x in o if x>p] or [len(b)])
                try: tk=tokens(b[p:e])
                except Exception as x: err+=1; print(si,i,x,b[p:e].hex()); continue
                f.write(f'{si}:{i}\t{show(tk)!r}\n')
                for k,x in tk:
                    if k=='c': T[x.hex()]+=1
                    else: ch+=len(x)
    print('오류',err,'글자',ch,len(T)); print(T.most_common(90))
