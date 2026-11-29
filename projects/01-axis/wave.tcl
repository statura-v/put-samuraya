open_vcd packet.vcd
foreach signal {clk rst_n start first_byte length tvalid tready tdata tlast} {
    log_vcd /tb_axis_packet/$signal
}
run all
close_vcd
quit
