import sys,os;sys.path.insert(0,'scripts')
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import im,txt,numpy as np
NB=txt.NB
FS={}
ONLY=[x for x in os.environ.get('ONLY','').split(',') if x]
NP=10; ME=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else None
import zlib
def f(n):
    if n not in FS: FS[n]=im.F(f'obj/{n}.g1t')
    return FS[n]
BG={}
def bg(n,ix,key):
    """같은 모양 단추들에서 글자(와 그 둘레)를 뺀 화소끼리의 중앙값 = 글자 없는 바탕"""
    if (n,key) not in BG:
        S=[f(n).get(i) for i in ix]; A=im.alpha_box(S[0]); g=6 if n!='HexSelSen' else 9; b=(A[0]+g,A[1]+4,A[2]-g,A[3]-4); V=np.stack(S)[...,:3].astype(float)
        for k,a in enumerate(S):
            B,_,_=im.ink(a,b); B=im.despeck(im.noedge(B)); M=im.cv2.dilate(B.astype(np.uint8),im.K3,iterations=2)>0; V[k,b[1]:b[3],b[0]:b[2]][M]=np.nan
        import warnings; warnings.simplefilter('ignore'); r=S[0].copy(); m=np.nanmedian(V,0); hole=np.isnan(m[...,0]); r[...,:3]=np.nan_to_num(m)
        if hole.any(): r[...,:3]=im.cv2.inpaint(np.ascontiguousarray(r[...,:3]),hole.astype(np.uint8),3,im.cv2.INPAINT_TELEA)
        BG[n,key]=r
    return BG[n,key]
def mine(n,i): return (not ONLY or n in ONLY) and (ME is None or zlib.crc32(f'{n}{i}'.encode())%NP==ME)
def ap(n,ix,t,box=None,ins=None,x0=None,x1=None,**k):
    F=f(n); k.setdefault('mode','flat')
    for i in ix:
        if not mine(n,i): continue
        a=F.done[i].copy() if i in F.done else F.get(i)
        try:
            b=box
            if b is None:
                A=im.alpha_box(a); s=ins if ins is not None else (6 if A[3]-A[1]>30 else 4); b=[A[0]+s,A[1]+s,A[2]-s,A[3]-s]
                if x0 is not None: b[0]=A[0]+x0
                if x1 is not None: b[2]=A[0]+x1
            im.redraw(a,t,b,**k); F.put(i,a)
        except Exception as e: print('실패',n,i,t,repr(e))
def seq(n,start,step,words,**k):
    for j,t in enumerate(words.split()): ap(n,range(start+j*step,start+j*step+step),t.replace('_',' '),**k)
def gothic(n,ix,t,x0,**k): ap(n,ix,t,x0=x0,ins=3,font=NB,st=.4,**k)
R=range
def buttons():
    n='SenryakuMainShita'
    seq(n,0,5,'내정 군사 인사 대외 정보 진행 개간 상업 치안 기술 축성 금광 거래 이동 수송 전투 공투 징병 훈련 제조 전술 등용 포상 다기 다회 임명 추방 첩보 배신 유언 적대 공물 동맹 권고 절연')
    seq(n,175,3,'다이묘 나라 외교 영지 가신'); ap(n,R(190,195),'다기'); seq(n,195,3,'뒤로 저장'); ap(n,R(201,206),'불러오기'); seq(n,206,3,'환경_설정 병법_교서'); seq(n,217,3,'데모_플레이 게임_종료 가신 낭인 설득 진압 승낙 거부 포박 등용 석방 처단')
    seq(n,266,1,'내정 군사 인사 대외 정보',ins=3)
    for i,t in zip(R(286,292),'년 월 봄 여름 가을 겨울'.split()): ap(n,[i],t,ins=0,hs=1)
    for ix,t in((R(253,256),'조언'),(R(256,259),'무장'),(R(259,262),'지도'),(R(262,265),'위임')): gothic(n,ix,t,25)
    for ix,t,x in((R(302,304),'개입',22),(R(304,306),'로그',22),(R(306,308),'로그 종료',12),(R(308,310),'앞으로',23),(R(310,312),'뒤로',23),(R(316,318),'중지',33)): gothic(n,ix,t,x)
    n='SenryakuHannyou'
    seq(n,0,2,'다이묘 우호 동맹 영지 무장 병력 금 군량 철포 다기 철갑선 국명 다이묘_가문 성주 금 군량 무장 병력 훈련 철포 치안 석고 상업 기술 기법 문화 계통 성방 행동 위임 독음 이름 다이묘_가문 소재 신분 충성 정치 전투 교양 매력 보병 기마 철포 나이 천성 다기 철갑선 행동 생년 수령 출진_횟수 반영 이름 종류 등급 가격 소유 전술 필요_기법 쟁패 부모',ins=2,st=.8)
    ap(n,R(128,133),'확정',x0=32)
    for ix,t,x in((R(170,172),'정렬',21),(R(172,174),'일괄',21),(R(174,176),'전환',33),(R(176,178),'목록',33),(R(338,340),'자동',21),(R(358,360),'확인',18)): gothic(n,ix,t,x)
    seq(n,185,5,'최소 절반 최대 절반',x0=25); seq(n,205,5,'쌀_판매 쌀_구매 철포 다기 수여 몰수 철포 철갑 외교 영지 무장 다기 무장 다기 성내 금 군량 철포 병력')
    ap(n,R(340,345),'확정',x0=36,mode='row'); seq(n,349,3,'직할 내정형 군사형'); seq(n,360,3,'가신 낭인'); ap(n,R(366,369),'확인',x0=36); seq(n,369,5,'최소 절반 최대 절반',x0=25)
    n='ButaiHenseiShita'
    ap(n,R(0,5),'확정',x0=32); seq(n,5,5,'무장_일괄 병력 병과_일괄',ins=3); gothic(n,R(64,66),'자동',21); gothic(n,R(66,68),'일괄',21); seq(n,68,5,'보병 기마 철포')
    n='HexUnit'
    seq(n,128,5,'전술 전령 퇴각 직접 돌격 철포 활쏘기 대포 이웃국 성내 권고 배신 출진 이동 폐문',ins=4); ap(n,R(204,207),'저장'); ap(n,R(207,212),'불러오기'); seq(n,212,3,'환경_설정 병법_교서 게임_종료 게임_중단 목표_확인')
    for i,t,x in((228,'스킵',18),(230,'위 화면',16),(232,'대기',22),(234,'명령',16),(236,'정보',22),(238,'중지',33)): gothic(n,R(i,i+2),t,x)
    n='MainKunisentaku'
    ap(n,R(0,3),'저장'); ap(n,R(3,8),'불러오기'); seq(n,8,3,'환경_설정 병법_교서'); seq(n,19,3,'데모_플레이 게임_종료 게임_중단 목표_확인 가신 낭인 설득 진압 승낙 거부 포박 직할 군사형 내정형 등용 석방 처단 노멀 하드')
    for i,t,x in((122,'목록',33),(124,'나라',22),(126,'확정',18),(128,'정보',22)): gothic(n,R(i,i+2),t,x)
    n='Common'
    for i,t in((8,'예'),(11,'아니요')): ap(n,R(i,i+3),t)
    gothic(n,R(14,17),'기능',33); gothic(n,R(17,20),'뒤로',20)
    n='ComTutor'
    for i,t,x in((6,'중지',33),(8,'로그',20),(10,'로그 종료',12),(12,'앞으로',23),(14,'뒤로',23)): gothic(n,R(i,i+2),t,x)
    n='HexSelSen'; ap(n,R(200,205),'확정',x0=32); gothic(n,R(205,207),'전체 해제',15)
    SK='속공 질풍 간파 월벽 대회군 급습 고무 진정 도발 혼란 유언 화공 수공 화우 위광 허보 투척|폭탄 조야복 창벽 창차 파성추 미카와혼 일령|구족 난전 활자세 불화살 일제|사격 화살비 돌파 돌진 풍림|화산 맹진 수레|바퀴진 저격 우중|사격 연격 삼단|사격 조격 대통 구니|쿠즈시'
    G={}
    for j in range(len(SK.split())):
        c=f(n).get(j*5)[20,3,:3].astype(int); G.setdefault(int(np.argmax(c)),[]).append(j)
    for g,J in G.items():
        for j in J:
            t=SK.split()[j]
            for s_ in range(5):
                if mine(n,j*5+s_): ap(n,[j*5+s_],t,ins=8,bg=bg(n,[q*5+s_ for q in J],(g,s_)),h=20 if '|' not in t else 34,w=52,cen=1)
    n='ShinbuShita'
    ap(n,R(0,5),'확정',x0=36); ap(n,R(5,8),'얼굴',mode='tex'); ap(n,R(8,13),'성명',mode='tex'); ap(n,R(13,18),'독음',mode='tex'); seq(n,18,3,'능력 적성',mode='tex'); ap(n,R(24,29),'생년',mode='tex'); ap(n,R(29,34),'부모',mode='tex'); seq(n,34,3,'상성 성격',mode='tex')
    gothic(n,R(136,138),'지움',20); gothic(n,R(142,144),'종류 변경',12)
    n='ShoMainShita'
    SC='전국의_동란 비약의_때 노부나가_포위망 패왕의_후계자 군웅집결 몽환대전봉 천하포무 데도리강_전투 혼노지의_변 신겐_상경'.split()
    for j,t in enumerate(SC):
        for s_ in range(3):
            i=1+j*3+s_
            if mine(n,i): B_=bg(n,[1+q*3+s_ for q in range(10)],s_); ap(n,[i],'년',x0=52,x1=75,bg=B_,hs=1); ap(n,[i],t.replace('_',' '),x0=90,x1=230,align='r',bg=B_)
    GB=[31,34,39,44,49,52,57,62]
    for r,t in((R(31,34),'신무장 등장'),(R(34,39),'소재·신분 설정'),(R(39,44),'나이 일괄 변경'),(R(44,49),'초기화'),(R(49,52),'SP 무장 등장'),(R(52,57),'소재·신분 설정'),(R(57,62),'초기화'),(R(62,65),'다이묘 무장 변경')):
        for i in r:
            s_=i-r[0]
            if mine(n,i): ap(n,[i],t,bg=bg(n,[q+s_ for q in (GB if s_<3 else [34,39,44,52,57])],('g',s_)))
    ap(n,R(82,85),'게임 시작',mode='tex')
    ap(n,R(65,68),'확정',x0=36); ap(n,R(85,88),'확정',x0=32)
    for n in('ShoMainUe','SaveLoadUe'):
        F=f(n)
        O=[0,1,2,3,4,5,6,7,8,9]
        for i,t in zip(O,SC):
            ap(n,[i],'년',box=[44,0,68,32],hs=1); ap(n,[i],t.replace('_',' '),box=[90,0,235,32],align='r')
    import bgspec; do('ShoMainShita',[0],lambda a: bgspec.press(np.zeros_like(a),*((lambda w:((w[1]+w[3])//2-28,(w[1]+w[3])//2,(w[1]+w[3])//2+28))(im.bb(a[...,3]>60)),(lambda w:(w[0]+w[2])//2)(im.bb(a[...,3]>60)))))
    n='ShoOptShita'; ap(n,R(0,3),'확정',x0=32); gothic(n,R(76,78),'지움',20)
    n='SouhaHenseiShita'; ap(n,R(0,5),'확정',x0=36); ap(n,R(5,8),'무장 일괄',ins=3); gothic(n,R(16,18),'자동',21)
    n='SouhaShita'; ap(n,R(0,5),'확정',x0=36); ap(n,R(5,10),'확인',x0=36); gothic(n,R(32,34),'해제',20)
    n='SaveLoadShita'
    for i in list(R(3,11))+list(R(25,33)): ap(n,[i],'데이터가 없습니다',box=[45,8,200,40])
    for i in list(R(14,22))+list(R(36,44)): ap(n,[i],'플레이 시간',box=[90,22,215,44])
    ap(n,R(44,46),'최신!',box=[0,0,50,28])
def do(n,ix,fn):
    for i in ix:
        if mine(n,i):
            F=f(n); a=(F.done[i] if i in F.done else F.get(i)).copy()
            try: r=fn(a); F.put(i,a if r is None else r)
            except Exception as e: print('실패',n,i,repr(e))
RG={}
def rings(n,G,don=None):
    """둥근 메뉴 아이콘 묶음 G=[(첫 번호, 구역들)...]: 상태별로 테두리 본을 만든다"""
    geo=None
    for s in range(max(c for _,c,_ in G)):
        P,Z=[],[]
        for st,c,zs in G:
            if s>=c or don and st not in don: continue
            a=f(n).get(st+s); z=np.zeros(a.shape[:2],bool)
            for x0,y0,x1,y1 in zs: z[max(0,y0-3):y1+3,max(0,x0-4):x1+4]=1
            P.append(a); Z.append(z)
        if P:
            r=im.ringpool(P,Z,geo); geo=r[2]
            for st,c,_ in G:
                if s<c: RG[n,st+s]=r
PEND=None
def grp():
    global PEND; PEND=[]
def end(don=None):
    """모아 둔 아이콘을 테두리 본과 함께 그린다"""
    global PEND; Q,PEND=PEND,None; n=Q[0][0]
    if any(mine(n,i) for q in Q for i in R(q[1],q[1]+q[2])): rings(n,[q[1:4] for q in Q],don)
    for q in Q: ic(*q[:4],*q[4],**q[5])
def ic(n,s,c,zones,*t,**k):
    if PEND is not None: PEND.append((n,s,c,zones,t,k)); return
    for i in R(s,s+c): do(n,[i],lambda a: im.icon(a,zones,t,ring=RG.get((n,i)),**k))
def _ic(n,s,c,zones,*t,**k): do(n,R(s,s+c),lambda a: im.icon(a,zones,t,**k))
def strip(n,i,t,k,mode=0): do(n,[i],lambda a: im.strip(a,t,min(int(8+24*k)+4,180)))
def more():
    n='C256_ShoMainShita'; CZ=[[3,17,26,37],[26,30,38,44],[16,41,43,61]]; HZ=[[4,17,25,36],[25,26,41,44],[16,42,43,60]]; CT=(('이어',3,19,36,38),('하기',17,40,50,59)); HT=(('처음',3,19,36,38),('부터',17,40,50,59))
    GZ=[[4,17,27,37],[26,24,42,43],[11,40,26,55],[26,44,42,61]]; SZ=[[2,17,23,36],[22,26,39,42],[36,37,60,54],[4,38,28,55],[17,44,45,61]]; JZ=[[4,19,24,38],[24,28,41,47],[8,37,25,55],[23,44,41,61]]
    UZ=[[1,17,17,36],[17,25,34,40],[11,34,22,50],[21,42,38,58],[33,38,54,61]]; OZ=[[2,18,19,38],[18,26,34,43],[6,38,22,54],[20,46,35,58],[33,47,50,62]]; AZ=[[2,12,20,33],[16,20,36,42],[29,30,47,49],[44,36,63,54],[6,37,23,54],[22,44,42,61]]
    if ME is None or any(mine(n,i) for i in R(26)):
        rings(n,[(0,5,CZ),(5,3,HZ),(17,3,UZ)]); rings(n,[(8,3,GZ)]); rings(n,[(11,3,SZ),(14,3,JZ),(20,3,OZ),(23,3,AZ)],(11,14))
    ic(n,0,5,CZ,*CT); ic(n,5,3,HZ,*HT); ic(n,8,3,GZ,('군웅',5,19,38,38),('쟁패',12,40,45,59))
    ic(n,11,3,SZ,('신무장',3,20,48,38),('등록',15,40,48,59)); ic(n,14,3,JZ,('전국',4,21,37,40),('통신',10,41,43,60))
    ic(n,17,3,UZ,('튜토',3,20,37,39),('리얼',17,40,50,59)); ic(n,20,3,OZ,('옵션',7,33,47,55)); ic(n,23,3,AZ,('사실 무장',2,21,58,39),('편집',15,40,48,59))
    n='C256_ShoOptShita'
    grp()
    ic(n,0,3,[[1,31,42,60],[40,44,55,60]],('무장',5,28,37,44),('파일',16,45,48,61)); ic(n,3,5,[[1,32,50,60],[50,44,56,60]],('SP 무장',3,28,51,44),('파일',14,45,46,61))
    ic(n,8,3,[[1,43,63,58]],('병법 교서',2,42,62,58)); ic(n,11,6,[[2,31,38,45],[3,43,38,61]],('데이터',3,29,45,44),('삭제',6,45,38,61))
    end()
    n='C256_SouhaMenuShita'; grp(); ic(n,0,5,[[2,17,22,36],[21,28,40,47],[4,37,20,53],[19,43,47,63]],('중단',4,21,37,40),('데이터',5,41,51,59)); ic(n,5,5,CZ,*CT); ic(n,10,3,HZ,*HT); end()
    n='C256_ShinbuShita1'; grp(); ic(n,0,5,[[5,32,27,50],[26,42,44,61]],('작성',6,36,47,58)); ic(n,5,5,[[1,22,22,43],[22,37,38,55],[36,41,54,62]],('재편집',3,35,56,56)); ic(n,10,5,[[3,34,25,53],[25,41,44,61]],('삭제',5,36,46,58)); end()
    n='NewEditMenu'; grp(); ic(n,0,5,[[2,33,24,53],[24,42,44,61]],('편집',4,36,45,58)); ic(n,5,5,[[2,20,19,39],[18,31,35,48],[4,42,21,58],[20,46,36,62]],('반영',4,22,37,41),('설정',5,42,38,61)); ic(n,10,5,[[2,30,22,49],[20,38,37,56],[36,44,54,62]],('초기화',3,37,54,58)); end()
    n='C256_TsuushinMenu'
    grp()
    ic(n,0,5,[[0,31,64,45],[5,45,41,61]],('어느새',5,28,55,45),('통신',13,45,47,61)); ic(n,5,5,[[0,31,64,45],[5,45,41,61]],('엇갈림',5,28,55,45),('통신',13,45,47,61)); ic(n,10,5,[[1,31,64,45],[8,45,42,61]],('다운로드',2,29,62,45),('구매',14,45,48,61))
    end()
    W4=['어느새 통신 중지','어느새 통신 등록','배포 무장 선택','수신 무장 선택']
    for j,t in enumerate(W4):
        for s_ in R(5): 
            if mine(n,15+j*5+s_): ap(n,[15+j*5+s_],t,bg=bg(n,[15+q*5+s_ for q in R(4)],s_))
    for i,t in((35,'등록 중'),(36,'구매 완료'),(37,'수신 가능')): do(n,[i],lambda a,t=t: im.stamp(a,t))
    for i,t,k in((38,'배포 무장 선택',6),(39,'다운로드 구매',6.4),(40,'전국 통신',4),(41,'어느새 통신',6),(42,'엇갈림 통신',6)): strip(n,i,t,k)
    gothic(n,R(47,49),'삭제',20); gothic(n,R(49,51),'잔액 추가',12)
    n='C256_ShinbuUe'
    for i,t,k in((0,'신무장 작성',5),(1,'얼굴 선택',3.3),(2,'성명 설정',4),(3,'독음 설정',4),(4,'능력 설정',4),(5,'적성 설정',4),(6,'생년 설정',5),(7,'부모 설정',3.2),(9,'성격 설정',4),(10,'반영 설정',4),(11,'사실 무장 편집',6)): strip(n,i,t,k)
    n='C256_ShinbuUe1'
    for i,t,k in((0,'재편집',3),(1,'삭제',2.4),(2,'부모 설정',3.2),(3,'반영 설정',4),(4,'사실 무장 편집',6)): strip(n,i,t,k)
    strip('C256_ShoMainUe',0,'SP 무장 설정',5.4); strip('C256_ShoMainUe',1,'환경 설정',4); strip('C256_ShoOptUe',0,'병법 교서',4); strip('C256_SaveLoadUe',0,'불러오기',3); strip('C256_ShoOptBFileUe',3,'무장 파일',5); strip('C256_ShoOptBFileUe',4,'SP 무장 파일',6.3)
    do('C256_SaveLoadUe',[1],lambda a: im.stamp(a,'전투 중'))
    Y,M,C=('용장',[[8,1,33,33],[33,16,58,42]]),('맹장',[[6,1,34,33],[33,16,58,42]]),('지장',[[4,1,37,34],[33,16,58,42]])
    for n,ix in(('C256_ShoOptBFileUe',(Y,M,C)),('C256_SenryakuMainUe',(Y,M,C,Y,M,C)),('C256_SouhaUe',(M,Y,C))):
        for i,(t,z) in enumerate(ix): ic(n,i,1,z,(t,9,6,60,35),thr=180)
    for i,(t,z) in enumerate((M,Y,C)): ic('HexInfo256',20+i,1,z,(t,9,6,60,35),thr=180)
    CH='프롤로그 기본_진행 인재_활용 내정_충실 대외_공작 전투_준비 전투_해설 전투_실전 에필로그'.replace('_','~').split()
    for j,t in enumerate(CH):
        for b in(0,27): ic('C256_TutorShita',b+j*3,3,[[46,12,88,34],[10,33,91,54]],(f'제{j+1}장',44,12,88,33),(t.replace('~',' '),12,34,90,54))
    n='C256_ShoMainShita'
    for j,t in enumerate('입문 실력 초급 상급 표준 정지 있음 없음 있음 없음 있음 없음'.split()): ap(n,[26+j*2,27+j*2],t)
    n='C256_ShinbuShita2'
    for i,t in zip(R(12,26),'낮음 보통 높음 낮음 보통 높음 용장 맹장 지장 보통 맹장 고가 승려 닌자'.split()): ap(n,[i],t)
    ap(n,[26,27],'명',mode='tex',ins=2)
    n='C256_SouhaSensekiShita'
    for i in R(16): ic(n,i,1,[[31,38,51,58]],('소중대특'[i%4],32,40,51,57),frac=.62,line=(60,45,30))
    for i,t in zip(R(16,19),('보병','기마','철포')): ic(n,i,1,[[12,37,51,58]],(t,13,39,51,57),frac=.62,line=(60,45,30))
    n='C256_SouhaUe'
    def rec(a):
        im_=im.Image.fromarray(a); w=im.bb(a[...,3]>60); cx,cy=(w[0]+w[2])/2,(w[1]+w[3])/2; yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; m=(xx-cx)**2+(yy-cy)**2<23.5**2; f=[(255,245,190),(225,200,80),(205,180,30)]; a[m]=0
        im_=im.Image.fromarray(a)
        for k,t in enumerate(('기록','갱신')): r=txt.fit(t,38,19,stroke=1.2,fill=f,line=(110,70,10),ref='한글'); txt.over(im_,r,round(cx-r.width/2),round(cy-19+k*19+(19-r.height)/2))
        a[:]=np.array(im_)
    do(n,[7],rec); ap(n,[8,11],'하드',ins=1)
    BL=[(150,120,255),(110,90,250),(40,20,110)]; RD=[(255,30,60),(240,20,50),(90,10,40)]
    do(n,[9],lambda a: im.big(a.shape[1],a.shape[0],'목표 달성!',34,BL,(255,250,240),(70,60,90),1.8,3.2,maxw=150,x=7,y=5)); do(n,[10],lambda a: im.big(a.shape[1],a.shape[0],'목표 실패!',34,RD,(255,250,240),(90,40,50),1.8,3.2,maxw=150,x=7,y=5))
    do('C256_SouhaMenuUe',[1],lambda a: im.big(a.shape[1],a.shape[0],'군웅쟁패',62,RD,(255,240,215),(50,40,70),2.6,5,maxw=240,x=8,y=22))
    n='SenryakuMainUe'
    for i,t in zip(R(17,22),'다이묘 성주 군사 일반 낭인'.split()): ap(n,[i],t,ins=0,w=35 if len(t)>2 else 99)
    ic(n,22,1,[[7,3,53,30]],('수령',8,4,53,27)); ic('SouhaUe',61,1,[[7,3,53,30]],('수령',8,4,53,27))
    n='SouhaUe'; ap(n,[0],'달성!',ins=0)
    TT='수염_님과_오니쿠로 독안룡,_타오르다 북쪽의_효웅 공포!_다가오는_군신 오니_요시시게의_맹공 노장들의_연회 오다와라의_높은_벽 요새_고보 풍림화산의_악몽 피바람!_오케하자마 사나다_풍운록 반역의_전장 너구리에게_과분한_것 살무사와_새끼_살무사 천마_복멸 아버님과_함께 롯카쿠_닌자_강도단 쇼군의_역습 거악_폭발 다이고의_다도전 모장과_철갑선 칠난팔고를_내게 꺾이지_않는_세_화살 가부키모노의_분노 풍아한_싸움 아아,_공주도령 첫_대통 붉은곰의_고삐 남단의_용사들'.split()
    IX=[i for i in R(31,61) if i!=50]; assert len(TT)==len(IX),(len(TT),len(IX))
    for i,t in zip(IX,TT): ap(n,[i],t.replace('_',' '),align='l',box=[0,0,190,28],w=180,hs=1.0)
    ap('ShoOptBFileUe',[1],'수령')
    for n,ix in(('HexInfo16',(28,29)),('HexInfoTensei',(10,11))): seq(n,ix[0],1,'공 수',ins=2,st=.6)
    ap('HexInfo16',[44],'일째',ins=0); ap('HexInfo16',[45],'시',ins=0)
    credits()
def credits():
    D={0:'디렉터|고야마 히로유키',1:'리드 플래너|나카야마 시게키',2:'리드 프로그래머|마쓰우라 미나',3:'CG 디렉터|오노야마 교코',4:'사운드 디렉터|마쓰무라 유키',5:'플래너|시미즈 료헤이|프로그래머|다케우치 유타|후지모토 다이시|히로카와 소시|CG|니시자키 유라|간노 시오리|스기야마 히로아키|CG 제작 관리|마쓰나미 미키오|매뉴얼|가토 마사히로|가와치 마사히코|홍보|가네후리 유카|도키토모 마리',6:'협력|폰트웍스 주식회사|코에이 사인웍스',7:'프로듀서|오가사와라 겐이치',8:'제너럴 프로듀서|시부사와 코우'}
    def dr(a,t):
        l=a[...,:3].astype(int).mean(2); B=(a[...,3]>150)&(l>150); ys=B.any(1); L=[]; y=0
        while y<len(ys):
            if ys[y]:
                e=y
                while e<len(ys) and ys[e:e+2].any(): e+=1
                if e-y>5: L.append((y,e))
                y=e
            y+=1
        T=t.split('|'); 
        if len(L)!=len(T): raise ValueError(f'{L} {len(T)}')
        out=im.Image.new('RGBA',(a.shape[1],a.shape[0]))
        for (y0,y1),s_ in zip(L,T):
            xs=np.where(B[y0:y1].any(0))[0]; cx=(xs[0]+xs[-1]+1)/2; h=y1-y0+4; g=B[y0:y1]; c=np.median(a[y0:y1][g][:,:3],0); q=txt.render(s_,h*.86,stroke=3.2,fill=(35,55,95),line=(35,55,95)); r=txt.render(s_,h*.86,stroke=.0,fill=[(255,255,235),tuple(c),tuple(c*.95)],line=(35,55,95))
            for m in(q.filter(im.ImageFilter.GaussianBlur(1)),): txt.over(out,m,round(cx-m.width/2),max(0,round((y0+y1-m.height)/2)))
            txt.over(out,r,round(cx-r.width/2),max(0,round((y0+y1-r.height)/2)))
        return np.array(out)
    for i,t in D.items(): do('Ending',[i],lambda a,t=t: dr(a,t))
def badge():
    # 8점짜리 배지: 갈무리로 화소 단위로 찍는다
    from PIL import Image,ImageDraw,ImageFont
    def g(a,t,sz,box,col):
        x0,y0,x1,y1=box; q=a[y0:y1,x0:x1]; l=q[...,:3].astype(int).sum(2); q[...,:3]=np.median(q[...,:3][l<=np.percentile(l,35)],0)
        m=Image.new('1',(24,24)); d=ImageDraw.Draw(m); d.fontmode='1'; d.text((4,4),t,1,font=ImageFont.truetype(f'tools/galmuri/Galmuri{sz}.ttf',{7:8,9:10}[sz])); m=np.array(m); b=im.bb(m); m=m[b[1]:b[3],b[0]:b[2]]
        h,w=m.shape; y=y0+(y1-y0-h)//2; x=x0+(x1-x0-w)//2; assert h<=y1-y0 and w<=x1-x0,(t,w,h); a[y:y+h,x:x+w][m]=list(col)+[255]; return a
    def clr(a):   # 테두리와 바탕만 남긴다
        b=im.bb(a[...,3]>60); q=a[b[1]:b[3],b[0]:b[2]]; e=np.median(np.concatenate([q[:,0],q[:,-1]]),0); l=q[2:-2,2:-2].reshape(-1,4); d=np.median(l[l[:,:3].astype(int).sum(1)<=np.percentile(l[:,:3].astype(int).sum(1),35)],0); q[:]=e; q[1:-1,1:-1]=d; return a
    for i,t in enumerate('농상공귀남불닌'): do('SenryakuMainUe',[i],lambda a,t=t: g(clr(a),t,7,(1,1,im.bb(a[...,3]>60)[2]-1,im.bb(a[...,3]>60)[3]-1),(224,224,224)))
    for i,t in((24,'내'),(25,'군')): do('SenryakuMainUe',[i],lambda a,t=t: g(a,t,7,(13,2,22,12),(214,190,40)))
    for i,t,c in((83,'용',(205,245,155)),(84,'맹',(240,205,175)),(85,'지',(170,245,245))): do('ButaiHenseiShita',[i],lambda a,t=t,c=c: g(clr(a),t,7,(1,1,13,im.bb(a[...,3]>60)[3]-1),c))
    for i,t,c in((18,'맹',(240,205,175)),(19,'용',(205,245,155)),(20,'지',(170,245,245))): do('SouhaHenseiShita',[i],lambda a,t=t,c=c: g(clr(a),t,7,(1,1,13,im.bb(a[...,3]>60)[3]-1),c))
def run():
    import subprocess,pickle,time,os; t=time.time()
    P=[subprocess.Popen([sys.executable,'scripts/imspec.py',str(k)]) for k in range(NP)]
    for p in P: assert p.wait()==0
    D={}
    for k in range(NP):
        q=f'_out/_im{k}.pkl'
        for n,d in pickle.load(open(q,'rb')).items(): D.setdefault(n,{}).update(d)
        os.remove(q)
    for n,d in D.items():
        F=im.F(f'obj/{n}.g1t')
        for i,a in d.items(): F.put(i,a)
        F.save()
    import imfix; imfix.main(); [F.save() for F in imfix.FS.values()]
    print('이미지',sum(map(len,D.values())),'장',round(time.time()-t),'초')
if __name__=='__main__':
    if ME is None: run()
    else:
        import pickle; part=os.environ.get('PART','bm'); 'b' in part and buttons(); 'm' in part and (more(),badge())
        pickle.dump({n:F.done for n,F in FS.items() if F.done},open(f'_out/_im{ME}.pkl','wb'))
