# common.snr 의 이름 칸 전부 찾기
import struct,json,re,collections
B=open('romfs/scenario/common.snr','rb').read()
def z(b): return b.split(b'\0')[0].decode('cp932','replace')
PO,PS=None,68
def persons():
    r=[]; o=0xad8
    # 첫 레코드 정렬: 赤松 則英
    i=B.find('赤松'.encode('cp932')); 
    while B[i-PS:i-PS+2]!=b'' and i-PS>0xa00 and 0x81<=B[i-PS]<=0xfc and B[i-PS+18:i-PS+19] in(b'\x82',b'\x81') : i-=PS
    while i<0xdd00:
        s,g,a,b=z(B[i:i+9]),z(B[i+9:i+18]),z(B[i+18:i+35]),z(B[i+35:i+52])
        r.append((i,s,g,a,b)); i+=PS
    return r
if __name__=='__main__':
    R=persons(); print(len(R),R[0],R[-1])
    bad=[x for x in R if '\ufffd' in ''.join(x[1:]) or not x[1]]; print('이상',bad[:20])
    e=[x for x in R if x[0]>0xd900]; print(e)
