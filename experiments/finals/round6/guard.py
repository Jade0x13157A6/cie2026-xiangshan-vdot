"""Throttle only a private child process group. Never change OS thermal policy."""
import os,signal,sys,time,subprocess as sp,datetime,json
from pathlib import Path
run=Path(os.environ['RUN'])
power=Path('/sys/class/power_supply')
sensor=next((d/'temp' for d in Path('/sys/class/thermal').glob('thermal_zone*') if (d/'type').read_text().strip()=='x86_pkg_temp'),None)
def sample():
    ac=next(power.glob('AC*/online'),None)
    bat=next(power.glob('BAT*'),None)
    throttle=sum(int(p.read_text()) for p in Path('/sys/devices/system/cpu').glob('cpu[0-9]*/thermal_throttle/core_throttle_count'))
    return dict(throttle=throttle,ac=int(ac.read_text()) if ac else int(not bat),bat=int((bat/'capacity').read_text()) if bat else 100,state=(bat/'status').read_text().strip() if bat else 'desktop',temp=int(sensor.read_text())/1000 if sensor else -1,mem=int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])//1024)
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
if __name__=='__main__':
    log=(run/'guard.jsonl').open('x')
    def mark(event):print(json.dumps(dict(time=now(),event=event,**sample())),file=log,flush=True)
    cap=sample()['bat']
    def okay(s):return s['ac']==1 and s['bat']>=cap and s['state']!='Discharging' and s['mem']>3000
    adopt=sys.argv[1]=='--adopt'
    mark('start')
    if adopt:
        pid=int(sys.argv[2])
        assert pid==os.getpgid(pid)==os.getsid(pid)
    else:
        for i in range(150):
            h=sample()
            if okay(h) and 0<h['temp']<75:break
            time.sleep(2)
        else:sys.exit('preflight blocked')
        proc=sp.Popen(['nice','-n','15',*sys.argv[1:]],start_new_session=True)
        pid=proc.pid
    (run/'child.pid').write_text(str(pid))
    def alive():return Path(f'/proc/{pid}').exists() if adopt else proc.poll() is None
    def send(s):
        try:os.killpg(pid,s)
        except ProcessLookupError:pass
    t=next_read=0;alarms=[];duty=float(os.getenv('DUTY','.18'))
    deadline=time.monotonic()+float(os.getenv('WALL','900'))
    try:
        while alive():
            if time.monotonic()<next_read:
                send(signal.SIGSTOP)
                time.sleep(.006*(1-duty))
                send(signal.SIGCONT)
                time.sleep(.006*duty)
                continue
            next_read=time.monotonic()+.5
            h=sample()
            if time.monotonic()>t:mark('run');t=time.monotonic()+15
            send(signal.SIGSTOP)
            if h['temp']>=90 or not okay(h) or time.monotonic()>deadline:
                mark('hold')
                alarms=[a for a in alarms if time.time()-a<180]+[time.time()]
                duty=max(.035,duty*.70)
                if len(alarms)>=3 or not okay(h) or time.monotonic()>deadline:
                    (run/'BLOCK').write_text(now())
                    mark('blocked')
                    send(signal.SIGTERM);send(signal.SIGCONT)
                    if not adopt:proc.wait()
                    sys.exit(3)
                while alive():
                    time.sleep(5);h=sample()
                    if not okay(h) or time.monotonic()>deadline:break
                    if 0<h['temp']<=72:break
            time.sleep(.006*(1-duty))
            send(signal.SIGCONT)
            time.sleep(.006*duty)
    finally:send(signal.SIGCONT)
    mark('finished')
    if not adopt:sys.exit(proc.returncode)
