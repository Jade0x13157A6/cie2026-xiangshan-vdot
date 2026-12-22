"""One conditional resumption of the original stopped job. No retries on thermal lockout."""
from guard import *
d=Path(sys.argv[1]).resolve()
pre=Path(sys.argv[2])
pid=int((d/'child.pid').read_text())
def valid():
    f=Path('/proc',str(pid))
    return f.exists() and os.getpgid(pid)==os.getsid(pid)==pid and b'round5/physical.sh' in (f/'cmdline').read_bytes() and str(d.parents[1].parent)==os.readlink(f/'cwd')
def stop(reason):
    print(now(),reason,flush=True)
    if not valid():sys.exit('job changed, no signal sent')
    os.killpg(pid,signal.SIGTERM)
    try:os.killpg(pid,signal.SIGCONT)
    except ProcessLookupError:pass
    sys.exit(3)
while not (pre/'status').exists():time.sleep(3)
s=[json.loads(line) for line in (pre/'log').read_text().splitlines()]
assert (pre/'status').read_text().strip()=='0' and len(s)==61
def supplied(x):return x['ac']==1 and x['bat']>=s[0]['bat'] and x['state']!='Discharging' and x['mem']>3300
assert valid() and (d/'BLOCK').is_file()
print(now(), 'preflight',min(x['temp'] for x in s),max(x['temp'] for x in s),'throttles',s[-1]['throttle']-s[0]['throttle'],flush=True)
if sum(x['temp']>=92 for x in s)>=3:stop('recurrent overtemperature before resume')
if not all(supplied(x) and 0<x['temp']<80 and x['throttle']==s[0]['throttle'] for x in s+[sample()]):sys.exit('power/thermal hold')
(d/'BLOCK').rename(d/('preflight-'+str(time.time_ns())))
print(now(),'resumed',pid,flush=True)
base=s[-1]['throttle'];wall=0;events=[]
while not (d/'status').exists():
    if not valid():break
    if (d/'BLOCK').exists():stop('new thermal or power lockout')
    h=sample()
    if not supplied(h) or h['temp']>=97:stop('power or thermal limit')
    if h['throttle']>base:
        events=[t for t in events if time.monotonic()-t<180]+[time.monotonic()]
        print(now(),'throttle',h,flush=True)
        if len(events)>=3:stop('repeated throttling')
    if time.monotonic()>wall:print(now(),h,flush=True);wall=time.monotonic()+60
    base=h['throttle']
    time.sleep(2)
print(now(),'queue ended',flush=True)
