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
