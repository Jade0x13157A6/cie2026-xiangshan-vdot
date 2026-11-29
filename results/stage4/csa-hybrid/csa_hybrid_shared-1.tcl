read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/csa-hybrid/csa_hybrid_shared.sta.v}
link_design csa_hybrid_shared
create_clock -name virtual_clk -period 10
set_input_delay 0 -clock virtual_clk [all_inputs]
set_input_transition 0.05 [all_inputs]
set_output_delay 0 -clock virtual_clk [all_outputs]
set_load 0.005 [all_outputs]
set_case_analysis 0 [get_ports {mode[1]}]
set_case_analysis 1 [get_ports {mode[0]}]
check_setup
report_checks -path_delay max -group_path_count 3 -digits 4
report_worst_slack -max -digits 4
exit
