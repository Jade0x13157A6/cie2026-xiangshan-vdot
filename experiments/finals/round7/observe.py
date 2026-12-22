"""Read-only preflight for a thermally suspended job. Never sends signals."""
from guard import sample,now
import time,json
for i in range(61):
    print(json.dumps(dict(time=now(),**sample())),flush=True)
    if i<60:time.sleep(2)
