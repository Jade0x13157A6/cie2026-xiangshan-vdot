"""Small single-job probes only. Run at most one 0.4 ms slice per 20 ms while cool."""
from guard import *
assert os.getenv('RUN')
state=sample()
start=time.monotonic()
log=(run/'guard.jsonl').open('x')
def mark(e,h):print(json.dumps(dict(time=now(),event=e,**h)),file=log,flush=True)
def okay(h):return h['ac']==1 and h['state']!='Discharging' and h['bat']>=state['bat'] and h['mem']>3000
def cool(h):return okay(h) and 0<h['temp']<70
mark('start',state)
for i in range(120):
    if cool(sample()):break
    time.sleep(2)
else:sys.exit('no cool window')
p=sp.Popen(['nice','-n','19',*sys.argv[1:]],start_new_session=True)
(run/'child.pid').write_text(str(p.pid))
def send(sig):
    try:os.killpg(p.pid,sig)
    except ProcessLookupError:pass
send(signal.SIGSTOP)
t=0
while p.poll() is None:
    h=sample()
    if time.monotonic()>t:mark('sample',h);t=time.monotonic()+15
    if not okay(h) or h['temp']>=80:
        mark('cooling',h)
        while not cool(h) or (run/'BLOCK').exists():
            time.sleep(5);h=sample()
        time.sleep(2)
        continue
    for _ in range(12):
        send(signal.SIGCONT)
        time.sleep(.0004)
        send(signal.SIGSTOP)
        time.sleep(.020)
mark('finished',sample())
sys.exit(p.returncode)
