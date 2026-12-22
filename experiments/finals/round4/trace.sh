#!/bin/bash
# Add one observer on the host. Do not regenerate any RTL or change Difftest control.
set -euo pipefail
xs=$(head -1 round3/logs/overlay.log)
base=$(realpath ../../..)
dir=$(mktemp -d "$base/r4trace.XXXXXXXX")
echo "$dir"
cd "$dir"
cp -a "$xs/build/emu-compile" obj
cd obj
src=$xs/difftest/src/test/csrc/difftest/difftest.cpp
python3 - "$src" <<'PY'
from pathlib import Path
import sys
a='int Difftest::do_instr_commit(int i) {'
s=Path(sys.argv[1]).read_text()
assert s.count(a)==1
Path('trace.cpp').write_text(s.replace(a,a+'''
  // One line per commit packet, prior to the original comparisons.
  static FILE *r4 = fopen("packets.tsv","wx");
  if (!r4) abort();
  fprintf(r4,"%lu %d %lx %lx %u %u %x\\n",
       (unsigned long)get_trap_event()->cycleCnt,i,(unsigned long)proxy->pc,
       (unsigned long)dut->commit[i].pc,(unsigned)dut->commit[i].nFused+1,
       (unsigned)dut->commit[i].skip,(unsigned)dut->commit[i].instr);
'''))
PY
diff -u "$src" trace.cpp >../observer.diff || test $? = 1
cat >trace.mk <<'MK'
trace.o: trace.cpp
	$(CXX) $(CXXFLAGS) $(CPPFLAGS) $(OPT_FAST) -c -o $@ $<
trace-emu:
	$(LINK) $(LDFLAGS) $(subst difftest.o,trace.o,$(VK_USER_OBJS)) $(VK_GLOBAL_OBJS) $(VM_PREFIX)__ALL.a $(LOADLIBES) $(LDLIBS) $(LIBS) $(SC_LIBS) -o ../emu
MK
cd "$base/xs-env"
nice -n 10 nix --extra-experimental-features "nix-command flakes" develop --offline --no-write-lock-file -c make -C "$dir/obj" -f VSimTop.mk -f trace.mk -j1 VM_PARALLEL_BUILDS=1 OPT_SLOW=-O0 OPT_FAST=-O2 trace.o trace-emu
sha256sum "$dir/emu" "$xs/build/emu" "$dir/obj/VSimTop__ALL.a" "$xs/build/emu-compile/VSimTop__ALL.a"
