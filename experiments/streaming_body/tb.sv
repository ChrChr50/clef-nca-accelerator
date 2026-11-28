module tb;
    bit clk,reset,sense_valid,epoch_start,command_valid;
    logic [31:0] sense_seq,sense_time_us,epoch_seq,epoch_time_us;
    logic signed [15:0] pivot_px,tip_offset_px,felt_force_dN,command_dN,
        epoch_pivot_px,epoch_tip_offset_px,epoch_felt_force_dN,actuator_target_dN;
    logic epoch_valid;
    nca_body_stream dut(.*);
    always #5 clk=~clk;
    task step; @(posedge clk); #1; endtask
    initial begin
        reset=1;step;reset=0;epoch_start=1;step;
        if(epoch_valid || actuator_target_dN !== 0) $fatal;
        sense_seq=1;sense_time_us=5000;pivot_px=-9;tip_offset_px=16;felt_force_dN=-5;
        sense_valid=1;step;
        if(!epoch_valid || epoch_seq!==1 || epoch_pivot_px!==-9 || epoch_time_us!==5000) $fatal;
        epoch_start=0;sense_seq=2;command_valid=1;command_dN=-130;step;
        if(epoch_seq!==1 || actuator_target_dN!==-100) $fatal;
        sense_seq=3;step;sense_valid=0;epoch_start=1;command_dN=0;step;
        if(epoch_seq!==3 || actuator_target_dN!==0) $fatal;
        $display("PASS streaming body boundary"); $finish;
    end
endmodule
