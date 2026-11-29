read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/vialufix-hybrid-20261128-202048/nangate45/hybrid.sta.v}
link_design VIAluFix
create_clock -name core_clk -period 10 [get_ports clock]
set_input_delay 0 -clock core_clk [all_inputs -no_clocks]
set_input_transition 0.05 [all_inputs -no_clocks]
set_output_delay 0 -clock core_clk [all_outputs]
set_load 0.005 [all_outputs]
puts "=== DESIGN CHECK ==="
check_setup
puts "=== GLOBAL MAX PATHS ==="
report_checks -path_delay max -group_path_count 5 -digits 4
report_worst_slack -max -digits 4

puts "=== VDOT RESULT REGISTER PATHS ==="
report_checks -to [get_pins {u_37951/D u_37952/D u_37953/D u_37954/D u_37955/D u_37956/D u_37957/D u_37958/D u_37959/D u_37960/D u_37961/D u_37962/D u_37963/D u_37964/D u_37965/D u_37966/D u_37967/D u_37968/D u_37969/D u_37970/D u_37971/D u_37972/D u_37973/D u_37974/D u_37975/D u_37976/D u_37977/D u_37978/D u_37979/D u_37980/D u_37981/D u_37982/D u_37983/D u_37984/D u_37985/D u_37986/D u_37987/D u_37988/D u_37989/D u_37990/D u_37991/D u_37992/D u_37993/D u_37994/D u_37995/D u_37996/D u_37997/D u_37998/D u_37999/D u_38000/D u_38001/D u_38002/D u_38003/D u_38004/D u_38005/D u_38006/D u_38007/D u_38008/D u_38009/D u_38010/D u_38011/D u_38012/D u_38013/D u_38014/D u_38015/D u_38016/D u_38017/D u_38018/D u_38019/D u_38020/D u_38021/D u_38022/D u_38023/D u_38024/D u_38025/D u_38026/D u_38027/D u_38028/D u_38029/D u_38030/D u_38031/D u_38032/D u_38033/D u_38034/D u_38035/D u_38036/D u_38037/D u_38038/D u_38039/D u_38040/D u_38041/D u_38042/D u_38043/D u_38044/D u_38045/D u_38046/D}] -path_delay max -group_path_count 5 -digits 4
exit
