set p $::env(PDK)
set src $::env(PKG)
set variant $::env(VARIANT)
set stage $::env(STAGE)
read_lef $p/tech.lef
read_lef $p/NangateOpenCellLibrary.macro.lef
read_liberty $p/NangateOpenCellLibrary_typical.lib
read_verilog $src/artifacts/net/$variant.sta.v
link_design VIAluFix
source $src/constraints.tcl
source $p/setRC.tcl
proc snapshot {tag} {
    puts "R5 STAGE $tag"
    set file [open "$tag.cells" w]
    set block [ord::get_db_block]
    set core [$block getCoreArea]
    set dbu [$block getDbUnitsPerMicron]
    puts $file "$dbu [$core xMin] [$core yMin] [$core xMax] [$core yMax]"
    foreach inst [$block getInsts] {
        set m [$inst getMaster]
        lassign [$inst getLocation] x y
        puts $file "[$inst getName] [$m getName] $x $y [$m getWidth] [$m getHeight]"
    }
    close $file
    report_design_area
    write_db $tag.odb
}
proc timing {tag} {
    puts "R5 TIME $tag"
    foreach mode {max min} {
        report_worst_slack -$mode -digits 5
        report_wns -$mode -digits 5
        report_tns -$mode -digits 5
        report_checks -path_delay $mode -group_path_count 3 -format full_clock_expanded -fields {net fanout slew capacitance} -digits 5 -no_line_splits > $tag.$mode.rpt
    }
}
initialize_floorplan -utilization 38 -aspect_ratio 1 -core_space 6 -site FreePDK45_38x28_10R_NP_162NW_34O
source $p/make_tracks.tcl
insert_tiecells LOGIC0_X1/Z -prefix gnd_
insert_tiecells LOGIC1_X1/Z -prefix vdd_
set_routing_layers -signal metal2-metal10 -clock metal4-metal10
place_pins -hor_layers {metal3 metal5} -ver_layers {metal2 metal4} -min_distance 2 -min_distance_in_tracks
snapshot floor
timing floor
if {$stage eq "floor"} {exit}
global_placement -density 0.62 -pad_left 1 -pad_right 1
estimate_parasitics -placement
repair_design
detailed_placement
check_placement -verbose
estimate_parasitics -placement
snapshot placed
timing placed
clock_tree_synthesis -buf_list {CLKBUF_X1 CLKBUF_X2 CLKBUF_X3} -root_buf CLKBUF_X3 -sink_clustering_enable
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
snapshot tree
repair_timing -setup
repair_timing -hold -hold_margin 0.05 -max_buffer_percent 15
detailed_placement
check_placement -verbose
estimate_parasitics -placement
report_cts
report_clock_skew -setup -digits 5
report_clock_skew -hold -digits 5
snapshot cts
timing cts
global_route -guide_file route.guide -congestion_iterations 30 -congestion_report_file congestion.rpt -verbose
estimate_parasitics -global_routing
snapshot global
timing global
write_def global.def
source $src/artifacts/net/$variant.tcl
report_wire_length -global_route -summary
puts "R5 GLOBAL DONE"
