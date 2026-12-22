"""Start a queue only after the parent has recorded a successful exit."""
from runner import *
src=Path(sys.argv[1])
while not (src/'status').exists():time.sleep(5)
assert (src/'status').read_text().strip()=='0'
os.execvp(sys.executable,[sys.executable,'-B',*sys.argv[2:]])
