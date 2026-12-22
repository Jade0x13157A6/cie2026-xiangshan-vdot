"""Generate once, record the ELF and every image, and check before starting hardware."""
from series import *
from images import build
import shutil
root=Path(sys.argv[-1])
steps=int(sys.argv[1])
d=build(root,steps,sys.argv[2],steps!=2)
manifest=json.loads((d/'manifest.json').read_text())
elf=Path(manifest['elf'])
shutil.copy2(elf,d/elf.name)
for m in sys.argv[3:-1] or manifest['binaries']:audit(root,d,m)
