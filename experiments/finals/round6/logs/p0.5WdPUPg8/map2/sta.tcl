read_liberty {/home/jade/work/xiangshan-vdot/r5final.20261222/round5/pdk/NangateOpenCellLibrary_typical.lib}
read_verilog net.v
link_design Dot
create_clock -name core_clk -period 10 [get_ports clock]
set_input_delay 0 -clock core_clk [all_inputs -no_clocks]
set_input_transition 0.05 [all_inputs -no_clocks]
set_output_delay 0 -clock core_clk [all_outputs]
set_load 5 [all_outputs]

check_setup
report_checks -path_delay max -group_path_count 3 -digits 5
report_worst_slack -max -digits 5
report_tns -max -digits 5
exit
