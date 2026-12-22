"""Resolve archived inputs, allowing replay in a new scratch directory."""
from pathlib import Path
import os
def host():
    return Path(os.getenv('R2_HOST','../../../host.Q7NVEg'))
def run(name):
    key='R2_'+name.upper()
    if key in os.environ:return Path(os.environ[key])
    return Path((Path(__file__).parent/'logs'/(name+'.log')).read_text().splitlines()[0])
