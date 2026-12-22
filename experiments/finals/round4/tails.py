"""Independent row-major oracle, including store guards and padded K."""
from pathlib import Path
import ops,sys,random
sys.path.insert(0,'round3')
from export import pack16
from gemv import arr
rng=random.Random(20261220)
print(ops.preamble(),Path('round4/shanhai_gemv_f32.h').read_text().replace('#pragma once',''))
shapes=[(1,1),(3,7),(15,15),(16,16),(17,19),(28,48),(31,49),(39,63),(19,64),(33,65),(172,64),(64,172)]
for i,(r,k) in enumerate(shapes):
    a=[rng.randrange(-128,128) for _ in range(k)]
    w=[rng.randrange(-128,128) for _ in range(k*r)]
    g=[sum(x*y for x,y in zip(a,w[j*k:(j+1)*k])) for j in range(r)]
    print(arr(f'a{i}','int8_t',a+[0]*(-k%16)))
    print(arr(f'w{i}','uint8_t',pack16(bytes(x&255 for x in w),r,k)))
    print(arr(f'g{i}','int32_t',g))
print('static float scales[172],y[174];\nint main(void){enable(); for(int j=0;j<172;j++)scales[j]=(j+1)*0x1.345a8p-11f;')
for i,(r,k) in enumerate(shapes):
    print(f'''for(int j=0;j<174;j++)y[j]=-100000.f;
 if(shanhai_gemv_f32(a{i},w{i},y+1,{k},scales,0x1.512p-7f,{r}))return 1;
 for(int j=0;j<{r};j++)if(y[j+1]!=((float)g{i}[j]*scales[j])*0x1.512p-7f)return 2;
 if(y[0]!=-100000.f||y[{r+1}]!=-100000.f)return 3;''')
print('return 0;}')
