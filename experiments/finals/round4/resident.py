"""One call per matrix, 16-row output tiles. Preserve order and INT8 products."""
def emit(name):
    rv=name.startswith('rv')
    resident=name in ('keep','zero')
    assert name in ('keep','zero','loop','rvloop','rv2','rv1')
    s=['mv t1,%[w]','mv t2,%[d]','mv t5,%[s]','mv t6,%[rows]']
    if resident:
        # Keep each 8B stripe of qa for all 16-row blocks, in v0..v7.
        s+=['mv t0,%[a]','vsetivli zero,8,e8,m1,ta,ma']
        for j in range(8):s+=[f'vle8.v v{j},(t0)','addi t0,t0,8']
    s+=['1:']
    if rv:
        b=4 if name=='rvloop' else 8
        s+=['mv t0,%[a]','mv t3,%[k]','vsetivli zero,16,e32,m4,ta,ma','vmv.v.i v8,0']
        if name=='rv2':s+=['vmv.v.i v12,0']
        s+=['vsetivli zero,16,e16,m2,ta,ma','2:']
        if b==8:s+=['vl8re8.v v16,(t1)','addi t1,t1,128']
        for j in range(b):
            if b==4:s+=['vle8.v v16,(t1)','addi t1,t1,16']
            r=16+j if b==8 else 16
            target=12 if name=='rv2' and j%2 else 8
            s+=[f'lb t4,{j}(t0)',f'vsext.vf2 v6,v{r}',f'vwmacc.vx v{target},t4,v6']
        s+=[f'addi t0,t0,{b}',f'addi t3,t3,-{b}','bnez t3,2b']
        if name=='rv2':s+=['vsetivli zero,16,e32,m4,ta,ma','vadd.vv v8,v8,v12']
    else:
        if name=='zero':
            s+=['vsetvli t3,zero,e32,m8,ta,ma','vmv.v.i v8,0','vsetivli zero,8,e8,m1,ta,ma']
        else:
            s+=['vsetivli zero,8,e8,m1,ta,ma']+[f'vmv.v.i v{j},0' for j in range(8,16)]
        if not resident:s+=['mv t0,%[a]','mv t3,%[k]','2:']
        for j in range(8 if resident else 2):
            if not resident:s+=[f'vle8.v v{j},(t0)','addi t0,t0,8']
            w=16+8*(j%2)
            s+=[f'vl8re8.v v{w},(t1)','addi t1,t1,128']
            for i in range(8):
                r=8+i//2+4*(i%2)
                s+=[f'.word {0xce000057|(j<<15)|((w+i)<<20)|(r<<7):#x}']
        if not resident:s+=['addi t3,t3,-16','bnez t3,2b']
        s+=['vsetivli zero,4,e32,m1,tu,ma']+[f'vslideup.vi v{j},v{j+4},2' for j in range(8,12)]
    s+=['li t4,16','bge t6,t4,3f','mv t4,t6','3:','vsetvli zero,t4,e32,m4,ta,ma',
        'vle32.v v16,(t5)','vfcvt.f.x.v v8,v8','vfmul.vv v8,v8,v16','vfmul.vf v8,v8,%[scale]',
        'vse32.v v8,(t2)','addi t2,t2,64','addi t5,t5,64','addi t6,t6,-16','bgtz t6,1b']
    return 'static __attribute__((noinline,noclone)) void '+name+'''(const int8_t *a,const uint8_t *w,float *out,int kp,const float *s,float scale,int rows){
 asm volatile(
'''+''.join(' "'+op+'\\n"\n' for op in s)+''' : : [a]"r"(a), [w]"r"(w), [k]"r"((long)kp), [d]"r"(out), [s]"r"(s), [scale]"f"(scale), [rows]"r"((long)rows) : "t0","t1","t2","t3","t4","t5","t6","memory");
}
'''
if __name__=='__main__':
    import sys,io,contextlib,fusion
    i=int(sys.argv[1])
    modes=['loop','rvloop','rv1','rv2']+(['keep','zero'] if i!=6 else [])
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):fusion.generate(i)
    text=buf.getvalue()
    text=text[:text.index('static __attribute__((noinline)) void dequant')]+text[text.index('static const int8_t input'):text.index('static const uint8_t w8')]+text[text.index('static const uint8_t w16'):text.index('static __attribute__((noinline,noclone)) void u16')]+text[text.index('#define R '):]
    a=text.index('#define M ')
    b=text.index('static float y[R+1]')
    entries=['{0,'+m+',w'+('t' if m.startswith('rv') else '16')+',16,K}' for m in modes]
    text=text[:a]+''.join(map(emit,modes))+f'#define M {len(modes)}\n'+text[text.index('static const struct entry'):text.index('list[M]=')]+ 'list[M]={'+','.join(entries)+'};\n'+text[b:]
    a=text.index('    if(e.ff)')
    b=text.index('    stats[i]',a)
    print(text[:a]+'    e.ff(input,e.w,y,K,scales,a,ROWS);\n'+text[b:])
