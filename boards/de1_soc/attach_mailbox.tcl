# Source in a copy of the actual board system after loading it in Qsys 18.1.
proc attach_clef_smoke {lw_master clock_source reset_source offset} {
    if {![string is integer -strict $offset] || $offset < 0 || ($offset % 128) != 0} {
        error "Supply an unused 128-byte-aligned lightweight bridge offset"
    }
    add_instance clef_smoke clef_mailbox_smoke 1.0
    add_connection $clock_source clef_smoke.clock
    add_connection $reset_source clef_smoke.reset
    add_connection $lw_master clef_smoke.csr
    set_connection_parameter_value "$lw_master/clef_smoke.csr" baseAddress $offset
}
