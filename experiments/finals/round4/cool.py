"""Start lightweight AM builds after checking power and memory."""
from runner import *
while True:
    h=health()
    if h['ac']==1 and h['status']!='Discharging' and h['temp']<86 and h['mem']>2600:break
    time.sleep(3)
print(now(),h,flush=True)
os.execvp('nice',['nice','-n','10',sys.executable,'-B',*sys.argv[1:]])
