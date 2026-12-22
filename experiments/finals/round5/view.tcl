# Read-only reporting from an already routed database. No optimization or routing.
read_db $::env(DB)
set file [open global.cells w]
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
if {[catch {report_wire_length -global_route -summary} failure]} {puts "Wire length unavailable: $failure"}
if {[catch {save_image -width 1350 global.png} failure]} {puts "No GUI: $failure"}
