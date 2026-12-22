"""Conservative retry, locked before these prompts. Do not select again on this set."""
import mixed as m
prompts=('Bob wanted a new ball','A girl named Kate','The moon was bright','It was cold outside',
         'One day two dogs','The big ship','A little duck saw','She found a box',
         'They went to the zoo','There was a house','The rain stopped','A boy liked to run',
         'A little child sat','Dad made a cake','A baby bird fell','The blue kite','He was hungry',
         'One night a cat','They saw a fish','It was time for bed')
m.layer=0
tr=m.s.reference_traces(m.m,m.enc,prompts,80)
d=m.measure('holdout',0,tr)
v=m.measure('holdout',16,tr)
print('quality gate',m.ok(v,d))
