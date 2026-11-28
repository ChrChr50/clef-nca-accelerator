package require ::quartus::project
package require ::quartus::flow

set candidate epoch32
if {[llength $quartus(args)] == 1} { set candidate [lindex $quartus(args) 0] }
if {[llength $quartus(args)] > 1 || $candidate ni {grid epoch32 epoch16 epoch8banked}} {
    error "Usage: quartus_sh -t g5_map.tcl ?grid|epoch32|epoch16|epoch8banked?"
}
set top nca_epoch_core
if {$candidate eq "grid"} { set top nca_banked_state }

set script_dir [file dirname [file normalize [info script]]]
set root [file normalize [file join $script_dir .. .. .. ..]]
set sources [open [file join $root rtl core files.f] r]
set source_names [split [read $sources] \n]
close $sources

set build_dir [file join $root artifacts quartus de1_soc "g5_map_${candidate}_[clock seconds]_[pid]"]
file mkdir $build_dir
cd $build_dir
project_new g5_map
set_global_assignment -name FAMILY "Cyclone V"
set_global_assignment -name DEVICE 5CSEMA5F31C6
set_global_assignment -name TOP_LEVEL_ENTITY $top
set_global_assignment -name PROJECT_OUTPUT_DIRECTORY output_files
set_global_assignment -name NUM_PARALLEL_PROCESSORS 2
set_global_assignment -name VERILOG_MACRO "SYNTHESIS=1"
if {$candidate eq "grid"} { set_parameter -name STATE_W 32 }
if {$candidate eq "epoch16"} { set_parameter -name CONV_LANES 16 }
if {$candidate eq "epoch8banked"} {
    set_parameter -name CONV_LANES 8
    set_parameter -name BANKED_FEATURES 1
}
foreach source_name $source_names {
    set source_name [string trim $source_name]
    if {$source_name eq ""} { continue }
    if {$candidate eq "grid" && [file tail $source_name] ne "nca_banked_state.sv"} { continue }
    set source_path [file join $root $source_name]
    if {![file isfile $source_path]} { error "Missing RTL source: $source_path" }
    set_global_assignment -name SYSTEMVERILOG_FILE $source_path
}
export_assignments
puts "G5 candidate: $candidate ($top)"
puts "G5 synthesis reports: [file join $build_dir output_files]"
set failed [catch {execute_module -tool map} message]
project_close
if {$failed} { error "Analysis & Synthesis failed. $message" }
puts "Analysis & Synthesis complete. Collect g5_map.map.rpt and g5_map.map.summary."
