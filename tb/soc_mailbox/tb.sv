module tb;
    bit clk, reset, wr, take, result_valid, result_action;
    logic [6:0] addr;
    logic [31:0] wdata, rdata, sequence_out;
    logic available;
    logic [127:0] observation;
    nca_obs_mailbox dut(.*);
    always #5 clk = !clk;
    task step;
        @(posedge clk); #1;
    endtask
    task write_word(input int a, input int d);
        addr=a; wdata=d; wr=1; step; wr=0;
    endtask
    task check_reg(input int a, input int expected);
        addr=a; #1;
        if (rdata !== expected)
            $fatal(1,"run %0d tick %0d addr %h got %h expected %h",run_id,tick,a,rdata,expected);
    endtask
    integer fd, n, run_id, tick, latest, seq, consumed, dropped, applied, action;
    integer previous_run=-1, flight=-1, lost_count, last_lost, queued;
    integer ready_tick, decision, flight_ready, flight_action;
    logic [127:0] sample, expected_obs;
    string vectors;
    initial begin
        if (!$value$plusargs("vectors=%s",vectors)) $fatal;
        fd=$fopen(vectors,"r");
        if (!fd) $fatal;
        while (!$feof(fd)) begin
            n=$fscanf(fd,"%d %d %d %d %h %d %h %d %d %d %d %d\n",
                run_id,tick,latest,seq,sample,consumed,expected_obs,dropped,ready_tick,decision,applied,action);
            if (n != 12) $fatal;
            if (run_id != previous_run) begin
                reset=1; step; reset=0;
                check_reg('h1c,0);
                write_word('h18,latest);
                check_reg('h18,latest);
                previous_run=run_id; flight=-1; lost_count=0; last_lost=0; queued=0;
            end
            if (flight >= 0 && tick == flight_ready) begin
                result_valid=1; result_action=flight_action; step; result_valid=0; flight=-1;
            end
            for (int i=0;i<4;i++) write_word(4*i,sample[i*32+:32]);
            write_word('h10,seq);
            take=1;
            write_word('h14,1);
            take=0;
            if (dropped >= 0) begin
                lost_count++; last_lost=dropped;
            end else queued++;
            check_reg('h24,last_lost);
            check_reg('h28,lost_count);
            if (available !== (consumed >= 0)) $fatal(1,"dispatch availability");
            if (consumed >= 0) begin
                if (sequence_out !== consumed || observation !== expected_obs)
                    $fatal(1,"dispatch payload");
                take=1; step; take=0; flight=consumed; flight_ready=ready_tick; flight_action=decision; queued--;
                if (tick == flight_ready) begin
                    result_valid=1; result_action=flight_action; step; result_valid=0; flight=-1;
                end
            end
            check_reg('h1c,queued + (action<<3) + ((flight>=0)<<4) + ((applied>=0)<<5));
            check_reg('h20,applied<0 ? 0 : applied);
        end
        $display("PASS mailbox replay"); $finish;
    end
endmodule
