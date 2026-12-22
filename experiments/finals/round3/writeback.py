"""Ablate old-vd clearing and output writeback without changing VDOT2ACC or KV math."""
from pathlib import Path
import kernel as K,supply,fair,sys
original=K.program
modes=('pipe16','byte16','zero16','both16','seg16','inter16','split16')
def program(name):
    if name not in modes or name=='pipe16':return original(name)
    src=original('pipe16').replace('void pipe16','void '+name)
    def replace(src,a,b,new):
        i=src.index(' "'+a)
        end=src.index(b,i)
        return src[:i]+''.join(' "'+x+'\\n"\n' for x in new)+src[end:]
    if name in ('zero16','both16','seg16','inter16','split16'):
        src=replace(src,'vsetivli',' "1:',[
            'vsetivli zero,16,e64,m8,ta,ma','vmv.v.i v8,0','vsetivli zero,8,e8,m1,ta,ma'])
    if name in ('byte16','both16','inter16','split16'):
        # Both signed results always occupy bytes 0..7 and vl=8 throughout.
        ops=[op for j in range(8,16) for op in (f'vse8.v v{j},(t2)','addi t2,t2,8')][:-1]
        src=replace(src,'vsetivli zero,2,e32',' : :',ops)
    if name=='seg16':
        src=replace(src,'vsetivli zero,2,e32',' : :',['vsetivli zero,1,e64,m1,ta,ma','vsseg8e64.v v8,(t2)'])
    if name=='inter16':
        ops=['vle8.v v1,(t0)','addi t0,t0,8','vl8re8.v v16,(t1)','addi t1,t1,128','vle8.v v2,(t0)','addi t0,t0,8']
        for z in range(2):
            for j in range(8):
                if z==0 and j==4:ops+=['vl8re8.v v24,(t1)','addi t1,t1,128']
                ops+=[f'.word {0xce000057|((z+1)<<15)|((16+8*z+j)<<20)|((8+j)<<7):#x}']
        src=replace(src,'vle8.v v1',' "addi t3',ops)
    if name=='split16':
        for w in (16,24):
            src=src.replace(f' "vl8re8.v v{w},(t1)\\n"\n "addi t1,t1,128\\n"', ''.join(f' "vl4re8.v v{w+j},(t1)\\n"\n "addi t1,t1,64\\n"' for j in (0,4)))
        assert 'vl8re8' not in src
    return src
if __name__=='__main__':
    if sys.argv[1]=='model':
        m=sys.argv[2]
        assert m in modes
        print(fair.image('pipe16',2).replace(original('pipe16'),program(m).replace('void '+m,'void pipe16')))
    else:
        K.program=program
        for m in modes[1:]:K.variants[m]=(16,m)
        supply.generate(int(sys.argv[1]),modes)
