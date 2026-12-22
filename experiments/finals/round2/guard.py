"""Throttle only our foreground build group; never change host power or thermal settings."""
import os,sys,signal,time
from pathlib import Path
pid=int(sys.argv[1])
root=Path('/sys/class/thermal')
sensor=next(d/'temp' for d in root.glob('thermal_zone*') if (d/'type').read_text().strip()=='x86_pkg_temp')
assert pid!=os.getpgrp()
def stop(s,f): raise KeyboardInterrupt
signal.signal(signal.SIGTERM,stop)
try:
    while True:
        os.killpg(pid,0)
        temp=int(sensor.read_text())/1000
        if temp>=93:
            print(time.ctime(),temp,'pause 4s',flush=True)
            try:
                os.killpg(pid,signal.SIGSTOP)
                time.sleep(4)
            finally:os.killpg(pid,signal.SIGCONT)
        time.sleep(2)
except ProcessLookupError:pass
