"""Run a secondary, single-worker experiment at limited duty cycle."""
import subprocess,os,time,sys,signal
from pathlib import Path
sensor=next(d/'temp' for d in Path('/sys/class/thermal').glob('thermal_zone*') if (d/'type').read_text().strip()=='x86_pkg_temp')
p=subprocess.Popen(['nice','-n','15']+sys.argv[1:],start_new_session=True)
try:
    while p.poll() is None:
        time.sleep(.42)
        if p.poll() is not None:break
        os.killpg(p.pid,signal.SIGSTOP)
        time.sleep(.5)
        while int(sensor.read_text())>=91000 or int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])<1700000:
            time.sleep(1)
        os.killpg(p.pid,signal.SIGCONT)
finally:
    if p.poll() is None:os.killpg(p.pid,signal.SIGCONT)
sys.exit(p.wait())
