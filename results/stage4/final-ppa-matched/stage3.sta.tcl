read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/final-ppa-matched/stage3.sta.v}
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
report_checks -to [get_pins {u_41417/D u_41418/D u_41419/D u_41420/D u_41421/D u_41422/D u_41423/D u_41424/D u_41425/D u_41426/D u_41427/D u_41428/D u_41429/D u_41430/D u_41431/D u_41432/D u_41433/D u_41434/D u_41435/D u_41436/D u_41437/D u_41438/D u_41439/D u_41440/D u_41441/D u_41442/D u_41443/D u_41444/D u_41445/D u_41446/D u_41447/D u_41448/D u_41449/D u_41450/D u_41451/D u_41452/D u_41453/D u_41454/D u_41455/D u_41456/D u_41457/D u_41458/D u_41459/D u_41460/D u_41461/D u_41462/D u_41463/D u_41464/D u_41465/D u_41466/D u_41467/D u_41468/D u_41469/D u_41470/D u_41471/D u_41472/D u_41473/D}] -path_delay max -group_path_count 5 -digits 4
exit
