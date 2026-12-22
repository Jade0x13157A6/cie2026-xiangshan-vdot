"""Generate production-layout data from signed row-major INT8 with optional zero padding."""
import argparse,sys
from pathlib import Path
from kernel import program,gemv,matrix
from leaf import leaf
def pack16(raw,rows,k):
    if rows<=0 or k<=0 or rows*k!=len(raw):raise ValueError('invalid matrix extent')
    rpad=(rows+15)//16*16
    kpad=(k+15)//16*16
    z=bytearray(rpad*kpad)
    for i in range(rows):
        for j in range(k):
            z[(i//16)*16*kpad+(j//8)*128+(i%16)*8+j%8]=raw[i*k+j]
    return z
def check():
    for idx in range(8):
        r,k,x,w,gold=matrix(idx)
        row=bytes(w[i//8*8*k+j//8*64+i%8*8+j%8] for i in range(r) for j in range(k))
        assert pack16(row,r,k)==gemv.pack(w,r,k,16,False)
        if idx in (4,5):assert pack16(row[:172*k],172,k)==pack16(row,r,k)
        if idx==6:assert pack16(b''.join(row[i*k:i*k+172] for i in range(r)),r,172)==pack16(row,r,k)
    print('PASS 8 captured matrices including 172 -> 176 padding')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--check',action='store_true')
    a.add_argument('--header',choices=['frame','leaf'])
    a.add_argument('--pack',nargs=4,metavar=('ROWS','K','INT8','OUTPUT'))
    args=a.parse_args()
    if args.check:check()
    if args.pack:
        r,k,src,out=args.pack
        z=pack16(Path(src).read_bytes(),int(r),int(k))
        with open(out,'xb') as f:f.write(z)
    if args.header:
        print('''#pragma once
#include <stdint.h>
/* VLEN=128. Assumes VS enabled and vstart=0. One tile computes 16 rows.
 * a is zero padded to kp (positive multiple of 16). w is a 16-row stripe
 * from export.py --pack. d has space for 16 i32. n is kp/8, not kp.
 * Call with the standard scalar ABI, no live vectors across the call.
 * Requires the experimental 0xce000057 OPIVV extension.
 */''')
        print((leaf if args.header=='leaf' else program)('u16').replace('void u16','void shanhai_dot2acc16').replace('noinline','unused,noinline'))
