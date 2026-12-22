"""One run of the exact selected swg image on the actual eight-multiplier fallback."""
from pathlib import Path
import runner,series,sys,json
d=Path(sys.argv[1])
root=Path(sys.argv[2])
runner.core=runner.ws/'r2core.h79b0l4i/build/emu'
saved=runner.first(runner.r/'logs/save.log')/'tree'/runner.core.relative_to(runner.ws)
assert runner.sha(saved)==runner.sha(runner.core)
series.series(root,d,['swg'])
