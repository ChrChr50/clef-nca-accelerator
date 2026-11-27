module tb;
    logic clk=0, reset=1, read=0, write=0;
    logic [4:0] address;
    logic [3:0] byteenable;
    logic [31:0] writedata, readdata;
    clef_mailbox_smoke dut(.*);
    always #5 clk=!clk;
    int op, addr, value, lanes, fields;
    initial begin
        @(posedge clk); #1; reset=0;
        forever begin
            fields=$fscanf(32'h80000000,"%d %h %h %h",op,addr,value,lanes);
            if (fields != 4 || op == 2) $finish;
            address=addr>>2; writedata=value; byteenable=lanes;
            write=op==1; read=op==0;
            #1;
            $display("DATA %08h",readdata);
            $fflush();
            @(posedge clk); #1; write=0; read=0;
        end
    end
endmodule
