# 시나리오별 진행: camp.sh 번호(1~5) 다이묘좌표 초 모드 다이묘번호
export PYTHONUTF8=1; N=$1
Y=$((49+30*(N-1)))
timeout 40 python scripts/rp.py load7 w1 A w2 t:160,$Y w1.2 s:K${N}a t:160,$Y w1.5 >/dev/null
timeout 60 python scripts/begin.py $2 $((N==1?1:N==2?2:N==3?3:N==4?4:6)) | cut -c1-60
timeout $(($3+15)) python scripts/run3.py K$N $3 $4 - $5 | cut -c1-120
