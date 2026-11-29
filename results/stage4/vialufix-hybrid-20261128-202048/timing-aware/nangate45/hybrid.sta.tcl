read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/vialufix-hybrid-20261128-202048/timing-aware/nangate45/hybrid.sta.v}
link_design VIAluFix
create_clock -name core_clk -period 10 [get_ports clock]
set_input_delay 0 -clock core_clk [all_inputs -no_clocks]
set_input_transition 0.05 [all_inputs -no_clocks]
set_output_delay 0 -clock core_clk [all_outputs]
set_load 5 [all_outputs]
puts "=== DESIGN CHECK ==="
check_setup
puts "=== GLOBAL MAX PATHS ==="
report_checks -path_delay max -group_path_count 5 -digits 4
report_worst_slack -max -digits 4

puts "=== VDOT RESULT REGISTER PATHS ==="
report_checks -to [get_pins {u_41969/D u_41970/D u_41971/D u_41972/D u_41973/D u_41974/D u_41975/D u_41976/D u_41977/D u_41978/D u_41979/D u_41980/D u_41981/D u_41982/D u_41983/D u_41984/D u_41985/D u_41986/D u_41987/D u_41988/D u_41989/D u_41990/D u_41991/D u_41992/D u_41993/D u_41994/D u_41995/D u_41996/D u_41997/D u_41998/D u_41999/D u_42000/D u_42001/D u_42002/D u_42003/D u_42004/D u_42005/D u_42006/D u_42007/D u_42008/D u_42009/D u_42010/D u_42011/D u_42012/D u_42013/D u_42014/D u_42015/D u_42016/D u_42017/D u_42018/D u_42019/D u_42020/D u_42021/D u_42022/D u_42023/D u_42024/D u_42025/D u_42026/D u_42027/D u_42028/D u_42029/D u_42030/D u_42031/D u_42032/D u_42033/D u_42034/D u_42035/D u_42036/D u_42037/D u_42038/D u_42039/D u_42040/D u_42041/D u_42042/D u_42043/D u_42044/D u_42045/D u_42046/D u_42047/D u_42048/D u_42049/D u_42050/D u_42051/D u_42052/D u_42053/D u_42054/D u_42055/D u_42056/D u_42057/D u_42058/D u_42059/D u_42060/D u_42061/D u_42062/D u_42063/D u_42064/D}] -path_delay max -group_path_count 5 -digits 4
exit
