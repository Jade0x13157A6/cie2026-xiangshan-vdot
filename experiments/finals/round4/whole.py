"""Matrix loop in one asm invocation. A shared executable includes both RVV schedules."""
import model,resident,sys
modes=model.modes+('keep','zero','loop','rv1','rv2','rvloop')
def layout(m):
    if m in modes[8:]:return 'rv16' if m.startswith('rv') else 'u16'
    return model.layout(m)
K=model.K
def make(mode,steps,options,check=False):
    mm=layout(mode) if mode in modes[8:] else mode
    s=model.make(mm,steps,options,check)
    p=s.index('typedef void (*fn_t)')
    s=s[:p]+''.join(resident.emit(m) for m in modes[8:])+s[p:]
    a=s.index('\n};',s.index('static const Op table'))
    s=s[:a]+',\n'+',\n'.join('{0,'+m+','+('loop' if m in ('keep','zero') else m)+',0,0}' for m in modes[8:])+s[a:]
    s=s.replace('0x5ab20000u+'+str(model.modes.index(mm))+'u;', '0x5ab20000u+'+str(modes.index(mode))+'u;')
    assert '0x5ab20000u+'+str(modes.index(mode))+'u;' in s
    return s.replace('   for(int j=0;j<m->rows;j+=16)fn(','''   if(!op.rows)fn(qa,m->d,out,n,m->s,s,m->rows);
   else for(int j=0;j<m->rows;j+=16)fn(''')
if __name__=='__main__':print(make(sys.argv[1],int(sys.argv[2]),sys.argv[3],'kv' in sys.argv[4:]))
