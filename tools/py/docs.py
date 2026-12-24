"""release_manifest.json 값을 README·카페 글에 채운다"""
import json
R='../nobunaga-no-yabou-3ds-korean-patch/'; M=json.load(open(R+'release_manifest.json',encoding='utf8')); V=M['version']; A=M['asset']; REPO='nobunaga-no-yabou-3ds-korean-patch'
n=lambda x:f'{x:,}'
SH=[('02_scenario','시나리오 선택'),('03_menu','본편 명령'),('04_council','내정·무장 선택'),('05_event','시나리오 도입부'),('06_battle','군웅쟁패 전투'),('07_tutorial','튜토리얼'),('08_edit','신무장 한글 입력'),('12_honnoji','역사 이벤트'),('11_book','병법 교서'),('10_start','스타트 메뉴'),('09_ending','천하통일 엔딩')]
def w(p,t): open(R+p,'w',encoding='utf8',newline='\n').write(t.strip()+'\n')
rows='\n'.join('| '+' | '.join(f'![{b}](docs/images/{a}.png)' for a,b in SH[i:i+2])+' |' for i in range(0,len(SH),2))
w('README.md',f'''
# 노부나가의 야망 3DS 한글패치

닌텐도 3DS 일본판 **노부나가의 야망(信長の野望)**용 비공식 한국어 패치입니다. 본편과 군웅쟁패, 튜토리얼의 문장과 메뉴, 그림 글자를 한국어로 바꿨습니다.

- **게임 문장:** 명령·외교·전투 메시지, 월별 사건, 무장 열전, 시나리오 소개, 튜토리얼 9장, 병법 교서, 엔딩
- **이름:** 무장, 다이묘 가문, 나라, 다기, 전술
- **그림 글자:** 명령 버튼, 화면 제목, 전투 화면, 전술 연출, 튜토리얼 그림, 스태프 롤
- **로고·영상:** 타이틀 로고, 오프닝 동영상, HOME 메뉴 배너는 원본을 가리지 않고 작은 한글만 덧붙였습니다.
- **한글 입력:** 신무장 이름과 독음, 군단 이름을 한글로 입력할 수 있습니다.

고유 문장 4,846개와 메뉴·시스템 문자열, 이름을 모두 직접 번역했습니다. 현재 배포판은 **{V} ({M['date']})**입니다.

[패치 다운로드](https://github.com/snake759494/{REPO}/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

![타이틀](docs/images/01_title.png)

릴리즈에 첨부한 파일은 한글패치 **{A}** 하나입니다.

저장소에는 제작 소스와 한국어 번역만 공개합니다. 다음 파일은 넣지 않았습니다.
- 원본 `.3ds`와 패치를 적용한 `.3ds`
- 게임에서 추출한 파일
- 일본어 대사·해설 원문
- 글꼴 파일과 외부 실행 파일

GitHub가 자동으로 만드는 Source code ZIP/TAR는 저장소 소스를 압축한 것이며, 게임 파일이 아닙니다.

## 게임 소개 및 대상 버전

『노부나가의 야망』은 코에이 테크모 게임스가 2013년 9월 19일 일본에서 발매한 닌텐도 3DS용 역사 시뮬레이션 게임입니다. 『노부나가의 야망 무장풍운록』의 시스템을 바탕으로 만든 시리즈 첫 3DS 작품입니다. 전국시대 다이묘가 되어 52개국을 다스리며 천하통일을 노리고, 전투만 즐기는 **군웅쟁패** 모드도 있습니다.

이 패치는 **일본판 `.3ds`(타이틀 ID 00040000000FB200)**에만 적용됩니다. 파일 이름보다 아래 표의 크기와 해시가 맞는지가 중요합니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 타이틀 ID | 00040000000FB200 (CTR-P-BNBJ) |
| 원본 형식 | 일본판 .3ds (NCSD) |
| **원본 MD5** | `{M['source_md5']}` |
| 원본 크기 | {n(M['source_size'])} 바이트 |
| 원본 SHA-1 | `{M['source_sha1']}` |
| xdelta 파일 크기 | {n(M['asset_size'])} 바이트 |
| xdelta SHA-256 | `{M['asset_sha256']}` |
| 적용 결과 크기 | {n(M['output_size'])} 바이트 |
| 적용 결과 MD5 | `{M['output_md5']}` |
| 적용 결과 SHA-1 | `{M['output_sha1']}` |

원본 게임 파일은 사용자가 직접 준비해야 합니다.

## 패치 적용 방법

### 1. 해시 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\\Nobunaga no Yabou (Japan).3ds'
```

위 표와 다르면 적용을 중단하세요.

### 2. xdelta UI로 적용

1. 릴리즈에서 `{A}`를 받습니다.
2. xdelta3 패치를 지원하는 도구에서 **Apply Patch** 기능을 엽니다.
3. **Patch**에는 xdelta 파일을, **Source File**에는 해시가 일치하는 원본 `.3ds`를 선택합니다.
4. **Output File**에는 새 파일 이름을 지정합니다(예: `Nobunaga no Yabou (Korean).3ds`).

xdelta는 호환성을 위해 압축 없이(`-0 -S none`) 만들었습니다. xdelta 자체는 [공식 프로젝트](https://github.com/jmacd/xdelta)를 참고하세요.

### 명령줄로 적용

```powershell
.\\xdelta3.exe -d -B 536870912 -s '.\\Nobunaga no Yabou (Japan).3ds' '.\\{A}' '.\\Nobunaga no Yabou (Korean).3ds'
```

### 3. 실행

- 결과 `.3ds`를 Azahar 등 3DS 에뮬레이터에서 실행합니다. 데이터는 복호화(NoCrypto) 상태로 다시 묶었습니다.
- 실기에서는 CFW 환경에서 실행하거나 CIA로 변환해 설치합니다. 실기 실행은 직접 확인하지 못했습니다.
- 원본판에서 만든 에뮬레이터 상태저장은 쓰지 마세요.

## 스크린샷

| | |
| --- | --- |
{rows}

## 알려진 한계

- Azahar(에뮬레이터)에서 본편의 모든 명령과 전투, 다섯 시나리오의 진행, 역사 이벤트 전체와 선택 갈래, 튜토리얼 9장, 병법 교서, 군웅쟁패(목표 달성·실패 포함), 신무장 등록, 천하통일 엔딩과 스태프 롤을 확인했습니다. 일부는 치트로 진행했고, 모든 시나리오를 처음부터 끝까지 플레이하지는 않았습니다.
- 엇갈림 통신 상대와 주고받는 화면은 직접 띄워 보지 못했습니다(그림과 문장은 번역했습니다).
- 실기 실행은 직접 확인하지 못했습니다.
- 스태프 이름은 한자의 일반적인 읽기로 옮겨 실제 읽기와 다를 수 있습니다.

문제가 있으면 이슈로 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 저장소 구성

| 경로 | 내용 |
| --- | --- |
| `text/*.txt` | 한국어 번역(번호와 한국어만, 일본어 없음) |
| `text/dict/*.txt` | 이름·문자열 대조표(원문은 해시로 대체) |
| `tools/py/` | 빌드·글꼴·그림 글자·영상 자막·에뮬레이터 조작 스크립트 |
| `docs/` | 기술 설명, 재빌드 방법, 글꼴 정보, 스크린샷 |
''')
w('CHANGELOG.md',f'''
# 변경 기록

## {V} ({M['date']})

첨부 파일은 한글패치 `{A}`입니다. 원본 일본판 `.3ds`에 바로 적용합니다. v1.0을 적용한 파일이 아니라 **원본**에 적용해 주세요.

- 전체 문장을 원문과 다시 대조해 오역과 어색한 표현 30여 곳을 고치고, 용어·띄어쓰기·마침표·말투를 통일했습니다.
- 병법 교서에서 단추 밖으로 나가던 전술 이름과, 두 줄로 접혀 겹치던 질문을 고쳤습니다.
- 타이틀 안내 글자의 네모난 잘림을 없애고, 스타트 메뉴 아이콘과 전술 연출 글자를 원본 모양에 맞춰 다시 그렸습니다.
- 역사 이벤트(오케하자마, 기후 개명, 세 화살, 아즈치 성, 혼노지, 막부 개설 등)를 선택 갈래까지 재생해 확인했습니다.

## v1.0 (2026-12-24)

GitHub 첫 공개판입니다.

- 고유 문장 4,846개(명령·전투 메시지, 무장 열전, 튜토리얼, 병법 교서, 엔딩)와 메뉴·시스템 문자열을 직접 번역했습니다.
- 무장·가문·나라·다기·전술 이름을 한글로 바꿨습니다. 앞말 받침에 맞는 조사를 골라 쓰고, 긴 이름은 칸에 맞게 자동으로 좁혀 씁니다.
- 긴 문장은 게임 안에서 낱말 단위로 줄을 바꿉니다.
- 명령 버튼, 화면 제목, 전투 화면, 전술 연출, 튜토리얼 그림, 스태프 롤 등 그림 글자를 원본 위치와 크기에 맞춰 다시 그렸습니다.
- 타이틀 로고, 오프닝 동영상, HOME 메뉴 배너에는 원본을 가리지 않는 작은 한글을 넣었습니다.
- 신무장 이름·독음과 군단 이름을 한글로 입력할 수 있습니다.
''')
w('RIGHTS.md',open('../../노부나가의야망2/nobunaga-no-yabou-2-3ds-korean-patch/RIGHTS.md',encoding='utf8').read().replace('노부나가의 야망 2','노부나가의 야망').replace('스크립트에는 처리에','스크립트에는 처리에'))
w('docs/FONT_CREDITS.md','''
# 글꼴

| 글꼴 | 쓰인 곳 | 배포처 |
| --- | --- | --- |
| 나눔스퀘어네오 | 게임 본문 글꼴, 그림 글자, 동영상 자막, 배너 | 네이버 |
| 갈무리 | 아주 작은 그림 글자 | [Galmuri](https://github.com/quiple/galmuri) (SIL OFL) |
| 서울한강체 | 명령 버튼·화면 제목 등 붓글씨 느낌의 그림 글자 | 서울특별시 |

글꼴 파일은 저장소에 넣지 않았습니다. 재빌드할 때 상위 폴더의 `기본셋/`에 둡니다.
''')
w('docs/TECHNICAL.md','''
# 기술 설명

## 글자와 번역문

- 텍스트는 Shift-JIS입니다. 비어 있는 코드에 한글 2,350자를 배정하고 게임 글꼴(G1T)에 그려 넣었습니다(`ko.py`, `font.py`).
- 문장은 `msg/msgsec*.dat`에, 이름은 `scenario/common.snr`에, 메뉴와 시스템 문구는 실행 파일에 들어 있습니다. 문장은 제어 코드를 살려 구역마다 다시 묶고(`msgx.py`, `nmsg.py`, `build.py`), 실행 파일 문자열은 문자열 구역을 재배치해 넣습니다.
- 자리가 모자란 이름은 두 음절을 2바이트로 묶는 토큰을 쓰고, 화면에 그릴 때 펼칩니다.
- 조사(은/는, 이/가, 을/를 등)는 앞말의 받침을 보고 그릴 때 고릅니다.

## 실행 파일 수정

- 이름이 끼어 길어지는 문장은 칸의 폭을 재서 낱말 단위로 줄을 바꾸고, 그래도 넘치면 글자 폭을 줄입니다.
- 옆 칸과 겹치는 이름 칸은 화면 좌표별 최대 폭 표로 좁힙니다(`limits.py`).
- 이름·독음·군단 이름 입력판을 두 단계(첫소리와 모음 → 음절) 한글 입력판으로 바꿨습니다(`kbd.py`, `kbd1.py`). 독음 입력용 배경은 `GrpBG`의 끝에 103·104번으로 덧붙입니다.

## 그림 글자와 영상

- 원본 글자의 위치·크기·색을 재고 같은 자리에 한글을 다시 그립니다(`imspec.py`, `bgspec.py`, `arcspec.py`).
- 오프닝 동영상(MOFLEX)은 전체를 다시 압축하지 않고 자막이 놓이는 부분만 고칩니다(`movie.py`, `mofx.py`, `mobix.py`).
- HOME 메뉴 배너는 3D 로고 아래에 작은 한글 명판을 덧붙였습니다(`bnr.py`). 아이콘 제목도 한글입니다(`icon.py`).

## 검증

- Azahar를 백그라운드로 띄우고 스크립팅 RPC로 조작했습니다(`rp.py`, `play.py`, `auto.py`, `cmds.py`, `tut.py`, `battle.py`). 화면에 그려지는 글 목록을 읽어 남은 일본어를 찾았습니다(`objs.py`).
''')
w('docs/BUILD.md','''
# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow numpy numba opencv-python keystone-engine capstone`
- Git for Windows의 bash
- [3dstool](https://github.com/dnasdw/3dstool)의 `3dstool.exe` (`tools/3dstool/`에 둡니다)
- 원본 일본판 `.3ds`. MD5가 README 표의 값이어야 합니다.
- 글꼴(`docs/FONT_CREDITS.md`)

## 폴더 배치

```
상위 폴더/
  Nobunaga no Yabou (Japan).3ds
  기본셋/ (글꼴)
  저장소/
  _work/
    scripts/ (= tools/py)
    tr/out/  (= text의 b*, d*)
```

`rom.sh`, `mod.sh`, `launch.sh`, `kill.sh`와 에뮬레이터 조작 스크립트 안의 절대 경로는 자기 환경에 맞게 고칩니다.

## 순서 (`_work`에서, `PYTHONUTF8=1`)

```bash
mkdir -p scripts tr/out _view _out/exefs
cp ../저장소/tools/py/* scripts/
cp ../저장소/text/*.txt tr/out/
T=tools/3dstool/3dstool.exe
# 1) 원본 풀기
$T -xvt017f cci p0.cxi p1.cfa p7.cfa "../Nobunaga no Yabou (Japan).3ds" --header ncsdheader.bin
$T -xvtf cxi p0.cxi --header ncchheader.bin --exh exh.bin --plain plain.bin --exefs exefs.bin --romfs romfs.bin
$T -xvtf romfs romfs.bin --romfs-dir romfs
$T -xvtf exefs exefs.bin --exefs-dir exefs --header exefsheader.bin
$T -uvf exefs/code.bin --compress-type blz --compress-out code_dec.bin
# 2) 대조표 되살리기
python scripts/restore.py ../저장소/text/dict
# 3) 빌드 (순서를 지킵니다)
python scripts/build.py      # 글자, 글꼴, 실행 파일
python scripts/imspec.py     # 그림 글자
python scripts/bgdet.py && python scripts/bgspec.py     # 배경 글자
python scripts/kbdimg.py     # 입력판 배경
python scripts/arcspec.py    # 레이아웃 그림
python scripts/movie.py      # 오프닝 자막
python scripts/bnr.py && python scripts/icon.py         # HOME 메뉴
bash scripts/rom.sh          # → ../Nobunaga no Yabou (Korean).3ds
```
''')
# 카페 글
B='#ffe08a';BD='#d9a82e';P='<p>&nbsp;</p>\n'
sec=lambda t:P+f'<table style="border-collapse:collapse; width:100%; margin:36px 0 12px 0;"><tr><td style="background:{B}; color:#000; font-size:17px; font-weight:bold; padding:8px 14px; border:1px solid {BD};"> ㅁ {t}</td></tr></table>\n'
row=lambda a,b:f'<tr><td style="border:1px solid #999; padding:6px 10px; color:#000;" width="110"><b>{a}</b></td><td style="border:1px solid #999; padding:6px 10px; color:#000;">{b}</td></tr>\n'
img=lambda a,b,wd=400:f'<p style="text-align:center;"><img src="https://raw.githubusercontent.com/snake759494/{REPO}/main/docs/images/{a}.png" width="{wd}" alt="{b}"><br><span style="font-size:13px; color:#000;">{b}</span></p>\n'
li=lambda L:'<ul>\n'+''.join(f'<li>{x}</li>\n' for x in L)+'</ul>\n'
h=f'''<meta charset="utf-8">
<!--
제목: [3DS] 노부나가의 야망 (信長の野望) 한글패치 {V} 배포
-->
<div style="font-family:'Malgun Gothic',sans-serif; font-size:15px; line-height:1.8; color:#000; background:transparent; max-width:760px;">

<h2 style="font-size:22px; color:#000; border-bottom:3px solid {BD}; padding-bottom:6px;">[3DS] 노부나가의 야망 한글패치 {V}</h2>

'''+img('01_title','타이틀')
h+=sec('게임 정보')+'<table style="border-collapse:collapse; width:100%; font-size:14px;">\n'+row('원제','信長の野望')+row('기종','Nintendo 3DS')+row('발매','코에이 테크모 게임스, 2013년 9월 19일 (일본)')+row('장르','역사 시뮬레이션')+row('타이틀 ID','00040000000FB200 (CTR-P-BNBJ)')+'</table>\n'+P
h+='<p>『노부나가의 야망 무장풍운록』의 시스템을 바탕으로 만든 <b>시리즈 첫 닌텐도 3DS 작품</b>입니다.</p>\n'+P+'<p>전국시대 다이묘가 되어 내정과 외교, 전투로 <b>52개국 통일</b>을 노립니다. 시나리오는 1555년 전국의 동란부터 1582년 패왕의 후계자, 시대를 넘어 군웅이 모이는 군웅집결까지 있습니다.</p>\n'+P+'<p>전투만 즐기는 <b>군웅쟁패</b>, 나만의 무장을 만드는 <b>신무장 등록</b>, 아자이 부자의 만담으로 배우는 <b>튜토리얼</b>도 있습니다.</p>\n'
h+=sec('번역 범위')+li(['명령·외교·전투 메시지, 무장 열전, 튜토리얼, 병법 교서, 엔딩 등 <b>고유 문장 4,846개 전체</b>','무장·가문·나라·다기·전술 <b>이름 전체</b>','이름 뒤에 붙는 <b>조사 자동 선택</b> (이/가, 은/는, 을/를 등)','신무장·군단 이름 <b>한글 입력</b>','버튼, 화면 제목, 전투 화면, 전술 연출, 스태프 롤 등 <b>그림 글자</b>를 원본 위치·크기에 맞춰 다시 그림','타이틀 로고, 오프닝 동영상, HOME 메뉴 배너에 <b>작은 한글</b> 추가','모든 문장 직접 번역 (기계 번역 사용하지 않음)'])
h+='<p style="font-size:13px; color:#000;">※ 로고 원본은 가리지 않고 그대로 두었습니다.<br>※ 폰트: 나눔스퀘어네오(본문·그림 글자), 서울한강체(버튼·제목 등 그림 글자), 갈무리(아주 작은 글자)</p>\n'
h+=sec('스크린샷')+P.join(img(a,b,400) for a,b in SH)
h+=sec('적용 방법')+f'''<ol>
<li>아래 링크에서 <b>{A}</b>를 받습니다. (약 {M['asset_size']/1048576:.0f}MB)</li>
<li>원본은 <b>복호화된 일본판 .3ds</b>여야 합니다. 먼저 MD5를 확인해 주세요.</li>
<li>xdeltaUI의 Apply Patch 탭에서 Patch에 xdelta 파일, Source File에 원본 .3ds, Output File에 새 이름(예: <b>Nobunaga no Yabou (Korean).3ds</b>)을 지정하고 Patch를 누릅니다.</li>
<li>만들어진 .3ds를 Azahar 등 3DS 에뮬레이터에서 실행합니다.</li>
</ol>
{P}<p style="border:1px solid #999; border-left:4px solid {BD}; padding:8px 12px; font-size:13px; color:#000;">
원본: Nobunaga no Yabou (Japan).3ds — {n(M['source_size'])}바이트, MD5 {M['source_md5'].upper()}<br>
결과 MD5: {M['output_md5'].upper()}<br>
※ 원본판에서 만든 에뮬레이터 상태저장(세이브 스테이트)은 쓰지 마세요.</p>
'''
h+=sec('알려진 한계')+li(['본편의 모든 명령과 전투, 다섯 시나리오의 진행, 역사 이벤트 전체, 튜토리얼과 병법 교서, 군웅쟁패, 신무장 등록, 천하통일 엔딩을 에뮬레이터로 확인했습니다. 일부는 치트로 진행했고, 모든 시나리오를 처음부터 끝까지 플레이하지는 않았습니다.','엇갈림 통신 상대와 주고받는 화면은 직접 띄워 보지 못했습니다(그림과 문장은 번역했습니다).','<b>3DS 실기에서는 아직 확인하지 못했습니다.</b> 돌려 보신 분은 결과를 알려 주시면 큰 도움이 됩니다.'])
h+=sec('다운로드')+f'<p style="font-size:16px; color:#000;">👉 <a href="https://github.com/snake759494/{REPO}/releases/tag/{V}" target="_blank" style="color:#000;"><b>GitHub 릴리즈 {V} 받으러 가기</b></a></p>\n<p style="font-size:13px; color:#000;">한글패치(xdelta) 파일이 있습니다.</p>\n'
h+=P+'<p style="font-size:13px; margin-top:28px; color:#000;">게임 데이터는 포함되어 있지 않습니다. 정품에서 직접 덤프한 파일을 사용해 주세요.<br>진행이 멈추는 곳이나 오역·글자 깨짐을 발견하시면 댓글로 스크린샷과 장소를 함께 알려 주세요. 즐거운 플레이 되세요!</p>\n</div>\n'
open('../네이버카페_배포글.html','w',encoding='utf8',newline='\n').write(h); print('문서 완료')
