"""Second search, same calibration and screening only, new frozen holdout prompts."""
import mixed as model
from mixed import c,s,m,enc,dec,screen,steps,measure,ok,json,candidate
test=('A small boy sat down','The red car was fast','Lily put on a hat','A kitten was lost','One day it snowed','The sun came out','He saw a big bird','The girl had a doll','A little pig was sad','Anna and Sam went home')
assert len(set(c.CAL+screen+test))==len(c.CAL+screen+test)
tr=s.reference_traces(m,enc,screen,steps)
model.layer=0
d=measure('screen',0,tr)
choices=[]
for layer in range(5):
    model.layer=layer
    for n in (8,16,32,64):
        v=measure('layer'+str(layer),n,tr)
        if ok(v,d):choices.append((n,v['top1'],-v['trace_nll'],layer))
if choices:
    best,_,_,layer=max(choices)
    model.layer=layer
    print('frozen layer',layer,'rows',best,flush=True)
    tr=s.reference_traces(m,enc,test,steps)
    dt=measure('test',0,tr)
    mt=measure('test',best,tr)
    print('quality gate',ok(mt,dt))
    for n in (0,best):
        for prompt in test[:2]:print('greedy',n,json.dumps(s.greedy(m,candidate(n),enc,dec,prompt,128)))
