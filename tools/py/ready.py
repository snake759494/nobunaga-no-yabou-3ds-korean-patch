"""게임이 뜰 때까지 기다린다"""
import sys,time;sys.path.insert(0,'scripts');sys.path.insert(0,'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
t=time.time()
while time.time()-t<240:
    try:
        r=AzaharRPC(timeout=3)
        if any(v[0]==0x40000000fb200 for v in r.process_list().values()): print('준비',round(time.time()-t)); break
    except Exception: pass
    time.sleep(2)
