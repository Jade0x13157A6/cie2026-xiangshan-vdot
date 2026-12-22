"""One-shot restart of the already power limited queue after 2 min cool samples."""
from guard import *
d=Path(sys.argv[1])
samples=Path(sys.argv[2])
for _ in range(72):
    if not (d/'BLOCK').exists():break
    lines=[x for x in samples.read_text().splitlines() if "'temp': " in x and x[:19]>(d/'BLOCK').read_text()[:19]][-25:]
    temps=[float(l.split("'temp': ")[1].split(',')[0]) for l in lines]
    count=[int(l.split("'throttle': ")[1].split(',')[0]) for l in lines]
    h=sample()
    if h['ac']!=1 or h['state']=='Discharging' or h['mem']<3500:sys.exit('power or memory')
    if len(temps)==25 and max(temps)<81 and sum(temps)/25<68 and 0<h['temp']<76 and h['throttle']==count[-6]:
        print(now(),max(temps),h,flush=True)
        (d/'BLOCK').rename(d/('cool120-'+str(time.time_ns())))
        break
    time.sleep(5)
