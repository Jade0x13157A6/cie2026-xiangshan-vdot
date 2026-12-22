"""One worker per queue. Persist every attempt. No host configuration changes."""
from pathlib import Path
import subprocess as sp,sys,os,time,signal,shlex,json,hashlib,datetime
base=Path.cwd()
ws=base.parents[2]
r=base/'round4'
def first(log):return Path(log.read_text().splitlines()[0])
core=first(base/'round3/logs/overlay.log')/'build/emu'
ref=first(base/'round3/logs/ref2.log')/'build/riscv64-nemu-interpreter-so'
power=Path('/sys/class/power_supply')
sensor=next(d/'temp' for d in Path('/sys/class/thermal').glob('thermal_zone*') if (d/'type').read_text().strip()=='x86_pkg_temp')
def health():
    return dict(ac=int((power/'ACAD/online').read_text()),capacity=int((power/'BAT1/capacity').read_text()),charge=int((power/'BAT1/charge_now').read_text()),status=(power/'BAT1/status').read_text().strip(),mem=int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])//1024,temp=int(sensor.read_text())/1000)
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(root,tag,img=None,trace=False,cmd=None,limit=900000,cwd=None):
    out=root/tag
    out.mkdir()
    cwd=cwd or out
    if cmd is None:
        dut=first(r/'logs/trace.log')/'emu' if trace else core
        img=Path(img).resolve()
        cmd=[str(dut),'-s','0','-C',str(limit),'--diff',str(ref),'-i',str(img)]
        (out/'images.sha256').write_text(''.join(f'{sha(f)}  {f}\n' for f in [dut,ref,img]))
    cmd=['nice','-n','10',*map(str,cmd)]
    f=(out/'state.log').open('x')
    def mark(status,**kw):
        print(json.dumps(dict(time=now(),event=status,**health(),**kw)),file=f,flush=True)
    (out/'command').write_text('cd '+shlex.quote(str(cwd))+' && '+shlex.join(cmd)+'\n')
    print(now(),out,flush=True)
    cap=health()['capacity']
    def ok(h):return h['ac']==1 and h['status']!='Discharging' and h['capacity']>=cap-1 and h['mem']>=2000
    mark('preflight')
    for i in range(120):
        h=health()
        if ok(h) and h['temp']<86:break
        if not i%10:mark('deferred')
        time.sleep(3)
    else:raise SystemExit('unstable power or insufficient headroom')
    with (out/'run').open('xb') as log:
        proc=sp.Popen(cmd,cwd=cwd,stdout=log,stderr=sp.STDOUT,start_new_session=True)
        (out/'pid').write_text(str(proc.pid)+'\n')
        mark('started',pid=proc.pid)
        t=0
        pulse=os.getenv("R4_SECONDARY")=="1"
        while proc.poll() is None:
            h=health()
            if time.monotonic()>t:mark('running');t=time.monotonic()+45
            if not ok(h) or h['temp']>=91:
                try:
                    os.killpg(proc.pid,signal.SIGSTOP)
                    mark('pause')
                    time.sleep(4)
                    while proc.poll() is None:
                        a=health()
                        if ok(a) and a['temp']<=84:break
                        if time.monotonic()>t:mark('waiting');t=time.monotonic()+45
                        time.sleep(3)
                finally:
                    if proc.poll() is None:os.killpg(proc.pid,signal.SIGCONT)
            if pulse and os.getenv('R4_PRIMARY_DONE'):
                if Path(os.environ['R4_PRIMARY_DONE']).is_file():
                    mark('single-worker')
                    pulse=False
            if pulse:
                time.sleep(.48)
                if proc.poll() is not None:break
                os.killpg(proc.pid,signal.SIGSTOP)
                try:time.sleep(.80)
                finally:
                    if proc.poll() is None:os.killpg(proc.pid,signal.SIGCONT)
            else:time.sleep(.8)
    result=proc.returncode
    (out/'exit').write_text(str(result)+'\n')
    mark('exit',code=result)
    if result:raise SystemExit(result)
    if img is not None:
        txt=(out/'run').read_text()
        if not all(x in txt for x in ('Difftest enabled','HIT GOOD TRAP','Seed=0 ')):raise SystemExit('incomplete Difftest')
    (out/'PASS').write_text(now()+'\n')
def profile(root):
    imgs=first(base/'round3/logs/images.log')
    for m in ['u16','rv16']:run(root,m,imgs/(m+'.bin'),True)
if __name__=='__main__':profile(Path(sys.argv[1]).resolve())
