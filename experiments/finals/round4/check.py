from series import *
d=Path(sys.argv[1])
root=Path(sys.argv[-1])
for m in list(json.loads((d/'manifest.json').read_text())['binaries']):audit(root,d,m)
