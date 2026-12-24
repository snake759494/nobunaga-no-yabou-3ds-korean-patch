# 롬을 다시 만들지 않고 바뀐 파일만 에뮬레이터 mods 로 덮는다
cd "D:/3ds/노부나가의야망1/_work"; T=$(ls -d tools/azahar/*/user)/load/mods/00040000000fb200; mkdir -p $T/exefs $T/romfs
cp _out/code.bin $T/exefs/code.bin; cp _out/exh.bin $T/exheader.bin; cp -ru _out/romfs/* $T/romfs/
