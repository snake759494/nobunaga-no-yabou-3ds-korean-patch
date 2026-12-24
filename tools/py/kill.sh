# 이 작업폴더의 에뮬레이터만 종료
powershell -NoProfile -Command "Get-Process azahar -ErrorAction SilentlyContinue | Where-Object { \$_.Path -like 'D:\3ds\노부나가의야망1\*' } | Stop-Process -Force -Confirm:\$false"
