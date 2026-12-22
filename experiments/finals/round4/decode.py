"""Decode the verified guest tokens with the project's existing tokenizer."""
import csv,sys
from pathlib import Path
sys.path.insert(0,'../../scripts/final')
from stage4_stories_prepare import tokenizer
_,decode=tokenizer(Path('../../../models/stories260K/tok512.bin'))
tok=list(map(int,Path('round4/reference/tokens').read_text().split()))
for n in (6,16,128):
    if n<128:
        ids=[int(x['output']) for x in csv.DictReader(Path('round4/logs/feedback.csv').open()) if int(x['length'])==n]
        assert ids==tok[:n]
    else:ids=tok
    print('Host' if n==128 else 'RTL',n,repr(decode(ids)))
