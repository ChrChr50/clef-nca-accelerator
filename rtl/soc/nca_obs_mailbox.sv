// Single-clock 32-bit MMIO CSR bank. Addresses are byte offsets.
// The engine pulls a packet on take && available, sampling both outputs.
module nca_obs_mailbox (
    input  logic clk, reset,
    input  logic wr,
    input  logic [5:0] addr,
    input  logic [31:0] wdata,
    output logic [31:0] rdata,
    input  logic take,
    output logic available,
    output logic [127:0] observation,
    output logic [31:0] sequence_out,
    input  logic result_valid, result_action
);
    logic [127:0] staged;
    logic [31:0] staged_seq;
    logic [159:0] queue [0:3];
    logic [1:0] head, tail;
    logic [2:0] count;
    logic latest, busy, published, action;
    logic [31:0] flight_seq, action_seq, lost_seq, lost_count;
    wire commit_sample = wr && addr == 6'h14;
    wire replace_sample = latest && count != 0;
    wire reject_sample = !latest && count == 4;
    assign available = !reset && !commit_sample && !busy && count != 0;
    assign {sequence_out, observation} = queue[head];

    always_comb begin
        case (addr)
            6'h18: rdata = {31'b0, latest};
            6'h1c: rdata = {26'b0, published, busy, action, count};
            6'h20: rdata = action_seq;
            6'h24: rdata = lost_seq;
            6'h28: rdata = lost_count;
            default: rdata = 0;
        endcase
    end

    always_ff @(posedge clk) begin
        if (reset) begin
            staged <= 0;
            staged_seq <= 0;
            head <= 0;
            tail <= 0;
            count <= 0;
            latest <= 0;
            busy <= 0;
            published <= 0;
            action <= 0;
            flight_seq <= 0;
            action_seq <= 0;
            lost_seq <= 0;
            lost_count <= 0;
        end else begin
            if (wr) begin
                case (addr)
                    6'h00, 6'h04, 6'h08, 6'h0c: staged[addr[3:2]*32 +: 32] <= wdata;
                    6'h10: staged_seq <= wdata;
                    6'h18: if (!busy && count == 0) latest <= wdata[0];
                    default: ;
                endcase
            end
            if (commit_sample) begin
                if (replace_sample || reject_sample) begin
                    lost_seq <= replace_sample ? queue[head][159:128] : staged_seq;
                    lost_count <= lost_count + 1'b1;
                end
                if (replace_sample)
                    queue[head] <= {staged_seq, staged};
                else if (!reject_sample) begin
                    queue[tail] <= {staged_seq, staged};
                    tail <= tail + 1'b1;
                    count <= count + 1'b1;
                end
            end else if (take && available) begin
                flight_seq <= sequence_out;
                head <= head + 1'b1;
                count <= count - 1'b1;
                busy <= 1;
            end
            if (busy && result_valid) begin
                action <= result_action;
                action_seq <= flight_seq;
                published <= 1;
                busy <= 0;
            end
        end
    end
endmodule
