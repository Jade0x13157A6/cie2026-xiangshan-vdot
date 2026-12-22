read_liberty {/home/jade/work/xiangshan-vdot/vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib}
read_verilog {/home/jade/work/xiangshan-vdot/r3ppa.pEmG6zpO/pair/pair.sta.v}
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
report_checks -to [get_pins {u_45876/D u_45877/D u_45878/D u_45879/D u_45880/D u_45881/D u_45882/D u_45883/D u_45884/D u_45885/D u_45886/D u_45887/D u_45888/D u_45889/D u_45890/D u_45891/D u_45892/D u_45893/D u_45894/D u_45895/D u_45896/D u_45897/D u_45898/D u_45899/D u_45900/D u_45901/D u_45902/D u_45903/D u_45904/D u_45905/D u_45906/D u_45907/D u_45908/D u_45909/D u_45910/D u_45911/D u_45912/D u_45913/D u_45914/D u_45915/D u_45916/D u_45917/D u_45918/D u_45919/D u_45920/D u_45921/D u_45922/D u_45923/D u_45924/D u_45925/D u_45926/D u_45927/D u_45928/D u_45929/D u_45930/D u_45931/D u_45932/D u_45933/D u_45934/D u_45935/D u_45936/D u_45937/D u_45938/D u_45939/D u_45940/D u_45941/D u_45942/D u_45943/D u_45944/D u_45945/D u_45946/D u_45947/D u_45948/D u_45949/D u_45950/D u_45951/D u_45952/D u_45953/D u_45954/D u_45955/D u_45956/D u_45957/D u_45958/D u_45959/D u_45960/D u_45961/D u_45962/D u_45963/D u_45964/D u_45965/D u_45966/D u_45967/D u_45968/D u_45969/D u_45970/D u_45971/D u_46670/D u_46671/D u_46672/D u_46673/D u_46674/D u_46675/D u_46676/D u_46677/D u_46678/D u_46679/D u_46680/D u_46681/D u_46682/D u_46683/D u_46684/D u_46685/D u_46686/D u_46687/D u_46688/D u_46689/D u_46690/D u_46691/D u_46692/D u_46693/D u_46694/D u_46695/D u_46696/D u_46697/D u_46698/D u_46699/D u_46700/D u_46701/D}] -path_delay max -group_path_count 5 -digits 4
exit
