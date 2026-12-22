"""Generate production-layout data from signed row-major INT8 with optional zero padding."""
import argparse,sys
from pathlib import Path
def pack16(raw,rows,k):
    if rows<=0 or k<=0 or rows*k!=len(raw):raise ValueError('invalid matrix extent')
    rpad=(rows+15)//16*16
    kpad=(k+15)//16*16
    z=bytearray(rpad*kpad)
    for i in range(rows):
        for j in range(k):
            z[(i//16)*16*kpad+(j//8)*128+(i%16)*8+j%8]=raw[i*k+j]
    return z
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--pack',nargs=4,required=True,metavar=('ROWS','K','INPUT','OUTPUT'))
    r,k,src,out=a.parse_args().pack
    with open(out,'xb') as f:f.write(pack16(Path(src).read_bytes(),int(r),int(k)))
