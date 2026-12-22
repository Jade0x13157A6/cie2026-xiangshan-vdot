set p $::env(PDK)
read_lef $p/tech.lef
read_lef $p/NangateOpenCellLibrary.macro.lef
read_liberty $p/NangateOpenCellLibrary_typical.lib
read_verilog $::env(NET)
link_design VIAluFix
create_clock -name core_clk -period 10 [get_ports clock]
set_input_delay 0 -clock core_clk [all_inputs -no_clocks]
set_input_transition 0.05 [all_inputs -no_clocks]
set_output_delay 0 -clock core_clk [all_outputs]
set_load 5 [all_outputs]
source $p/setRC.tcl
initialize_floorplan -utilization 38 -aspect_ratio 1 -core_space 6 -site FreePDK45_38x28_10R_NP_162NW_34O
source $p/make_tracks.tcl
insert_tiecells LOGIC0_X1/Z -prefix gnd_
insert_tiecells LOGIC1_X1/Z -prefix vdd_
set_routing_layers -signal metal2-metal10 -clock metal4-metal10
place_pins -hor_layers {metal3 metal5} -ver_layers {metal2 metal4} -min_distance 2 -min_distance_in_tracks
report_design_area
write_db floor.odb
if {$::env(STAGE) eq "floor"} {exit}
global_placement -density 0.62 -pad_left 1 -pad_right 1
estimate_parasitics -placement
repair_design
detailed_placement
check_placement -verbose
report_design_area
write_db placed.odb
clock_tree_synthesis -buf_list {CLKBUF_X1 CLKBUF_X2 CLKBUF_X3} -root_buf CLKBUF_X3 -sink_clustering_enable
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
repair_timing -hold -hold_margin 0.05 -max_buffer_percent 15
detailed_placement
check_placement -verbose
report_cts
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
write_db cts.odb
if {$::env(STAGE) eq "cts"} {exit}
global_route -guide_file route.guide -congestion_iterations 30
estimate_parasitics -global_routing
write_db global.odb
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
if {$::env(STAGE) eq "global"} {exit}
detailed_route -output_drc route.drc -droute_end_iter 25 -or_seed 20261220
write_db routed.odb
write_def routed.def
puts "ROUTED [design_is_routed]"
extract_parasitics -ext_model_file $p/rcx_patterns.rules
write_spef routed.spef
read_spef routed.spef
report_design_area
report_checks -path_delay max -digits 4
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns
