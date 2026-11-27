module tb;
    logic clk=0, reset=1, read=0, write=0;
    logic [4:0] address;
    logic [3:0] byteenable;
    logic [31:0] writedata, readdata;
    clef_mailbox_smoke dut(.*);
    always #5 clk=!clk;
    logic [127:0] dispatched_obs;
    always @(posedge clk) if (dut.available) dispatched_obs <= dut.obs;
    int op, addr, value, lanes, fields;
    initial begin
        @(posedge clk); #1; reset=0;
        forever begin
            fields=$fscanf(32'h80000000,"%d %h %h %h",op,addr,value,lanes);
            if (fields != 4 || op == 2) $finish;
            address=addr>>2; writedata=value; byteenable=lanes;
            // Simulation-only engine seam. Op 3 publishes a Python NCA decision.
            if (op==3) force dut.action=value[0];
            write=(op==1 || op==3); read=op==0;
            #1;
            if (op==4) $display("DATA %032h",dispatched_obs);
            else $display("DATA %08h",readdata);
            $fflush();
            @(posedge clk); #1; write=0; read=0;
            if (op==3) release dut.action;
        end
    end
endmodule
