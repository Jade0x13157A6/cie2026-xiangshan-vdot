"""Resume an already throttled, stopped job only after sustained cooldown."""
import time,os,json,sys
from guard import sample,now,Path
d=Path(sys.argv[1])
pid=int((d/'child.pid').read_text())
deadline=time.monotonic()+float(sys.argv[2])
while not (d/'status').exists() and time.monotonic()<deadline:
    if not (d/'BLOCK').exists():
        time.sleep(8)
        continue
    n=0
    start=sample()
    while (d/'BLOCK').exists() and time.monotonic()<deadline:
        h=sample()
        print(now(),n,h,flush=True)
        if h['ac']!=1 or h['state']=='Discharging' or h['bat']<start['bat'] or h['mem']<3000:sys.exit('supply/memory hold')
        if h['throttle']==start['throttle'] and 0<h['temp']<=78:n+=1
        else:n=0;start=h
        if n>=19 and h['temp']<=75:
            if not (Path('/proc')/str(pid)).exists() or os.getpgid(pid)!=pid:sys.exit('job changed')
            (d/'BLOCK').rename(d/('cooled-'+str(time.time_ns())))
            print(now(),'resume',pid,flush=True)
            break
        time.sleep(5)
