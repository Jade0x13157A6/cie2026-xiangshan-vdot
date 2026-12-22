"""One existing throttled queue. Require 2 minutes of low temperatures and stable supply.
No automatic action on a battery drop or after 4 additional thermal lockouts.
"""
from guard import *
d=Path(sys.argv[1])
pid=int((d/'child.pid').read_text())
deadline=time.monotonic()+float(sys.argv[2])
history=[];n=0
while time.monotonic()<deadline and not (d/'status').exists():
    if not (d/'BLOCK').exists():
        history=[]
        time.sleep(10)
        continue
    h=sample()
    print(now(),h,flush=True)
    if h['state']!='Full' or h['ac']!=1 or h['mem']<3300 or h['bat']<99:sys.exit('supply/mem')
    if n>=4:sys.exit('repeated thermal lockouts')
    history=(history+[h])[-25:]
    temps=[v['temp'] for v in history]
    if len(temps)==25 and min(temps)>0 and max(temps)<=78 and sum(temps)/25<65 and h['temp']<=70 and h['throttle']==history[-4]['throttle']:
        if not Path('/proc',str(pid)).exists() or os.getpgid(pid)!=pid:sys.exit('PID changed')
        if (d/'BLOCK').exists():
            (d/'BLOCK').rename(d/('cool120-'+str(time.time_ns())))
            print(now(),'resume',pid,flush=True);n+=1
        history=[]
    time.sleep(5)
