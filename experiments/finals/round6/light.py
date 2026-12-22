"""Permit a single short P2 probe after cooling. Never restart synthesis."""
from guard import sample,now
import sys,time,os
stable=0
for i in range(45):
    h=sample()
    print(now(),h,flush=True)
    if not h['ac'] or h['state']=='Discharging' or h['bat']<99:sys.exit(3)
    stable=stable+1 if 0<h['temp']<72 and h['mem']>3300 else 0
    if stable>=5:
        os.execv(sys.executable,[sys.executable,'-B','round6/guard.py','bash','round6/span.sh'])
    time.sleep(2)
sys.exit(3)
