read_liberty $::env(PDK)/NangateOpenCellLibrary_typical.lib
read_db $::env(DBDIR)/$::env(WHICH).odb
create_clock -name core_clk -period 10 [get_ports clock]
set_input_delay 0 -clock core_clk [all_inputs -no_clocks]
set_input_transition 0.05 [all_inputs -no_clocks]
set_output_delay 0 -clock core_clk [all_outputs]
set_load 5 [all_outputs]
source $::env(PDK)/setRC.tcl
set_propagated_clock [all_clocks]
if {$::env(WHICH) eq "routed"} {
 puts "ROUTED [design_is_routed]"
 read_spef $::env(DBDIR)/routed.spef
 report_parasitic_annotation
} else {
 estimate_parasitics -global_routing
}
check_setup
report_design_area
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns -max -digits 4
report_tns -min -digits 4
report_checks -path_delay min -digits 4
report_checks -path_delay max -digits 4
puts "Vectorless defaults only"
report_activity_annotation
report_power -digits 6
