package require -exact qsys 18.1
set_module_property NAME clef_mailbox_smoke
set_module_property VERSION 1.0
set_module_property GROUP Clef
set_module_property DISPLAY_NAME "Clef mailbox smoke peripheral"
add_fileset QUARTUS_SYNTH QUARTUS_SYNTH "" ""
set_fileset_property QUARTUS_SYNTH TOP_LEVEL clef_mailbox_smoke
add_fileset_file nca_obs_mailbox.sv SYSTEM_VERILOG PATH ../../rtl/soc/nca_obs_mailbox.sv
add_fileset_file clef_mailbox_smoke.sv SYSTEM_VERILOG PATH clef_mailbox_smoke.sv TOP_LEVEL_FILE
add_interface clock clock end
add_interface_port clock clk clk Input 1
add_interface reset reset end
set_interface_property reset associatedClock clock
set_interface_property reset synchronousEdges BOTH
add_interface_port reset reset reset Input 1
add_interface csr avalon end
set_interface_property csr associatedClock clock
set_interface_property csr associatedReset reset
set_interface_property csr addressUnits WORDS
set_interface_property csr readLatency 0
set_interface_property csr readWaitTime 0
set_interface_property csr writeWaitTime 0
set_interface_property csr timingUnits Cycles
foreach {port role direction width} {
    address address Input 5
    read read Input 1
    write write Input 1
    writedata writedata Input 32
    byteenable byteenable Input 4
    readdata readdata Output 32
} {add_interface_port csr $port $role $direction $width}
