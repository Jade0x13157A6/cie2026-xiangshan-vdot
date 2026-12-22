from runner import *
root=Path(sys.argv[1])
run(root,'observer',cmd=['bash','round4/trace.sh'],cwd=base)
(r/'logs/trace.log').symlink_to('observer/run' if root==r/'logs' else root.relative_to(r/'logs')/'observer/run')
