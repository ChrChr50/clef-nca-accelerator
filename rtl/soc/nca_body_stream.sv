// Single-clock streaming body boundary. Producer supplies one coherent frame.
// A strobe at an epoch boundary samples the latest frame (new arrival wins).
module nca_body_stream (
    input logic clk, reset, sense_valid, epoch_start, command_valid,
    input logic [31:0] sense_seq, sense_time_us,
    input logic signed [15:0] pivot_px, tip_offset_px, felt_force_dN,
    input logic signed [15:0] command_dN,
    output logic epoch_valid,
    output logic [31:0] epoch_seq, epoch_time_us,
    output logic signed [15:0] epoch_pivot_px, epoch_tip_offset_px, epoch_felt_force_dN,
    output logic signed [15:0] actuator_target_dN
);
    logic have_frame;
    logic [111:0] latest, active;
    wire [111:0] arriving = {sense_seq,sense_time_us,pivot_px,tip_offset_px,felt_force_dN};
    assign {epoch_seq,epoch_time_us,epoch_pivot_px,epoch_tip_offset_px,epoch_felt_force_dN} = active;
    always_ff @(posedge clk) begin
        if (reset) begin
            have_frame <= 0;
            epoch_valid <= 0;
            active <= 0;
            latest <= 0;
            actuator_target_dN <= 0;
        end else begin
            if (sense_valid) begin
                latest <= arriving;
                have_frame <= 1;
            end
            epoch_valid <= epoch_start && (sense_valid || have_frame);
            if (epoch_start && (sense_valid || have_frame))
                active <= sense_valid ? arriving : latest;
            if (command_valid)
                actuator_target_dN <= command_dN > 100 ? 16'sd100 :
                    command_dN < -100 ? -16'sd100 : command_dN;
        end
    end
endmodule
