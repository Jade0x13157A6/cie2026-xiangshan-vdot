read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/csa-lite/csa_current.mapped.v}
link_design csa_current

create_clock -name virtual_clk -period 10

set_input_delay 0 -clock virtual_clk [all_inputs]
set_input_transition 0.05 [all_inputs]

set_output_delay 0 -clock virtual_clk [all_outputs]
set_load 0.005 [all_outputs]

puts "===== DESIGN CHECK ====="
check_setup

puts "===== CRITICAL PATHS ====="
report_checks -path_delay max -group_path_count 5

puts "===== WORST SLACK ====="
report_worst_slack -max

exit
