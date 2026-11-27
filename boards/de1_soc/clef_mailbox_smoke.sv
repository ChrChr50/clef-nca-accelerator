/* Board bring-up only. Word-addressed Avalon-MM slave, one clock, no waits. */
module clef_mailbox_smoke (
    input logic clk, reset,
    input logic [4:0] address,
    input logic read, write,
    input logic [3:0] byteenable,
    input logic [31:0] writedata,
    output logic [31:0] readdata
);
    wire whole_write = write && (&byteenable);
    wire [6:0] offset = {address, 2'b00};
    logic [4:0] staged_valid;
    logic [31:0] malformed_count;
    logic fault, active, action;
    logic [127:0] obs;
    logic [31:0] seq, active_seq, csr;
    logic available;
    wire submit = whole_write && address == 5;
    wire complete = whole_write && address == 18 && active;
    wire mailbox_write = whole_write && address < 16 &&
                         (!submit || (&staged_valid));
    nca_obs_mailbox mailbox(.clk, .reset, .wr(mailbox_write), .addr(offset),
        .wdata(writedata), .rdata(csr), .take(available), .available,
        .observation(obs), .sequence_out(seq), .result_valid(complete),
        .result_action(action));

    always_ff @(posedge clk) begin
        if (reset) begin
            malformed_count <= 0;
            staged_valid <= 0;
            fault <= 0;
            active <= 0;
            action <= 0;
            active_seq <= 0;
        end else begin
            if (whole_write && address < 5) staged_valid[address] <= 1;
            if (submit) staged_valid <= 0;
            if (whole_write && address == 19) fault <= 0;
            if ((write && !(&byteenable)) || (submit && !(&staged_valid))) begin
                fault <= 1;
                malformed_count <= malformed_count + 1'b1;
            end
            if (available) begin
                active_seq <= seq;
                action <= ^{obs, seq};
                active <= 1;
            end
            if (complete) active <= 0;
        end
    end
    always_comb begin
        readdata = 0;
        if (read) begin
            if (address < 16 || (address >= 20 && address <= 29)) readdata = csr;
            else case (address)
                16: readdata = 32'h434c5301; // CLS, smoke ABI revision 1
                17: readdata = active_seq;
                18: readdata = {31'b0, active};
                19: readdata = {31'b0, fault};
                31: readdata = 1; // timing capability revision
                30: readdata = malformed_count;
                default: readdata = 0;
            endcase
        end
    end
endmodule
