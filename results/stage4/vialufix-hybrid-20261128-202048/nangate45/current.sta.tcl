read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/cie2026-jade-vdot/results/stage4/vialufix-hybrid-20261128-202048/nangate45/current.sta.v}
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
report_checks -to [get_pins {u_37861/D u_37862/D u_37863/D u_37864/D u_37865/D u_37866/D u_37867/D u_37868/D u_37869/D u_37870/D u_37871/D u_37872/D u_37873/D u_37874/D u_37875/D u_37876/D u_37877/D u_37878/D u_37879/D u_37880/D u_37881/D u_37882/D u_37883/D u_37884/D u_37885/D u_37886/D u_37887/D u_37888/D u_37889/D u_37890/D u_37891/D u_37892/D u_37893/D u_37894/D u_37895/D u_37896/D u_37897/D u_37898/D u_37899/D u_37900/D u_37901/D u_37902/D u_37903/D u_37904/D u_37905/D u_37906/D u_37907/D u_37908/D u_37909/D u_37910/D u_37911/D u_37912/D u_37913/D u_37914/D u_37915/D u_37916/D u_37917/D u_37918/D u_37919/D u_37920/D u_37921/D u_37922/D u_37923/D u_37924/D u_37925/D u_37926/D u_37927/D u_37928/D u_37929/D u_37930/D u_37931/D u_37932/D u_37933/D u_37934/D u_37935/D u_37936/D u_37937/D u_37938/D u_37939/D u_37940/D u_37941/D u_37942/D u_37943/D u_37944/D u_37945/D u_37946/D u_37947/D u_37948/D u_37949/D u_37950/D u_37951/D u_37952/D u_37953/D u_37954/D u_37955/D u_37956/D}] -path_delay max -group_path_count 5 -digits 4
exit
