"""Common ABI ablation. RISC-V caller-saved a0..a3 already carry the four arguments."""
import re,sys,subprocess
from pathlib import Path
import fair,kernel
def leaf(name,pad=0):
    src=kernel.program(name)
    decl=src[:src.index('{')].replace('noinline','naked,noinline')
    body=src[src.index(' "vsetivli'):src.index(' : :')]
    assert '%[' not in body
    for j in range(4):body=re.sub(r'\bt'+str(j)+r'\b','a'+str(j),body)
    # Basic asm only. No callee-saved integer or FP registers and no calls.
    return decl+'{\n asm volatile(\n'+body+' "ret\\n"\n'+(' ".fill '+str(pad)+',2,1\\n"\n' if pad else '')+');\n}\n'
def generate(pad):
    s=fair.image('old',2)
    for m in ['rv16','u16']:
        code=kernel.program(m)
        assert s.count(code)==1
        s=s.replace(code,leaf(m,pad))
    print(s)
if __name__=='__main__':generate(int(sys.argv[1]))
