read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/vialufix-hybrid-20261128-202048/timing-aware/nangate45/current.sta.v}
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
report_checks -to [get_pins {u_41823/D u_41824/D u_41825/D u_41826/D u_41827/D u_41828/D u_41829/D u_41830/D u_41831/D u_41832/D u_41833/D u_41834/D u_41835/D u_41836/D u_41837/D u_41838/D u_41839/D u_41840/D u_41841/D u_41842/D u_41843/D u_41844/D u_41845/D u_41846/D u_41847/D u_41848/D u_41849/D u_41850/D u_41851/D u_41852/D u_41853/D u_41854/D u_41855/D u_41856/D u_41857/D u_41858/D u_41859/D u_41860/D u_41861/D u_41862/D u_41863/D u_41864/D u_41865/D u_41866/D u_41867/D u_41868/D u_41869/D u_41870/D u_41871/D u_41872/D u_41873/D u_41874/D u_41875/D u_41876/D u_41877/D u_41878/D u_41879/D u_41880/D u_41881/D u_41882/D u_41883/D u_41884/D u_41885/D u_41886/D u_41887/D u_41888/D u_41889/D u_41890/D u_41891/D u_41892/D u_41893/D u_41894/D u_41895/D u_41896/D u_41897/D u_41898/D u_41899/D u_41900/D u_41901/D u_41902/D u_41903/D u_41904/D u_41905/D u_41906/D u_41907/D u_41908/D u_41909/D u_41910/D u_41911/D u_41912/D u_41913/D u_41914/D u_41915/D u_41916/D u_41917/D u_41918/D}] -path_delay max -group_path_count 5 -digits 4
exit
