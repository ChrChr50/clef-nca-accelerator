module nca_row_stage #(
    parameter integer CELLS=32, INPUTS=20, OUTPUTS=30, LANES=24,
    parameter integer STATE_W=16, WEIGHT_W=16, ACC_W=48, FRACTION=12, USE_RELU=1,
    parameter integer TAG_W=21, STREAM_INPUT=0, MASK_SKIP=0, USE_STEP_ENABLE=0,
    parameter integer CFG_ADDR_W=$clog2(INPUTS*OUTPUTS+OUTPUTS),
    parameter integer BANKED_OUTPUT=0, SYNC_INPUT=0,
    parameter integer SLOT_BITS=((CELLS*OUTPUTS+LANES-1)/LANES>1
        ? $clog2((CELLS*OUTPUTS+LANES-1)/LANES) : 1)
) (
    input wire clk, rst,
    input wire cfg_valid, cfg_bias, cfg_commit,
    input wire [CFG_ADDR_W-1:0] cfg_addr,
    input wire signed [ACC_W-1:0] cfg_data,
    output wire cfg_ready,
    output reg configured, config_error,
    input wire req_valid,
    output wire req_ready,
    input wire [TAG_W-1:0] req_tag,
    input wire [CELLS*INPUTS*STATE_W-1:0] req_values,
    input wire [LANES*STATE_W-1:0] stream_values,
    input wire [CELLS-1:0] req_mask,
    input wire step_enable,
    output wire [31:0] operand_term, operand_slot,
    output reg resp_valid,
    input wire resp_ready,
    output reg [TAG_W-1:0] resp_tag,
    output wire [CELLS*OUTPUTS*STATE_W-1:0] resp_values,
    output reg [CELLS-1:0] resp_mask,
    output reg [31:0] active_cycles, accumulator_saturations, output_saturations, issued_macs,
    input wire [SLOT_BITS-1:0] feature_read_address,
    output wire [LANES*STATE_W-1:0] feature_read_data
);
    localparam integer ROW_OUTPUT_WORDS=CELLS*OUTPUTS;
    localparam integer OUTPUTS_PER_LANE=(ROW_OUTPUT_WORDS+LANES-1)/LANES;
    localparam integer TERM_BITS=(INPUTS>1 ? $clog2(INPUTS) : 1);
    localparam integer DEST_BITS=$clog2(LANES*OUTPUTS_PER_LANE+1);
    localparam integer COMMON_COEFFICIENT=(OUTPUTS_PER_LANE%OUTPUTS==0);
    localparam integer PRODUCT_BITS=STATE_W+WEIGHT_W;
    localparam integer DOT_PRODUCT_BITS=PRODUCT_BITS+$clog2(INPUTS);
    localparam integer GUARDED_ACCUMULATOR_BITS=(ACC_W>DOT_PRODUCT_BITS ? ACC_W : DOT_PRODUCT_BITS)+1;
    localparam signed [GUARDED_ACCUMULATOR_BITS-1:0] ACCUMULATOR_MAX=( {{(GUARDED_ACCUMULATOR_BITS-1){1'b0}},
        1'b1} << (ACC_W-1))-1;
    localparam signed [GUARDED_ACCUMULATOR_BITS-1:0] ACCUMULATOR_MIN=-( {{(GUARDED_ACCUMULATOR_BITS-1){1'b0}},
        1'b1} << (ACC_W-1));
    reg signed [WEIGHT_W-1:0] kernel_weights [0:INPUTS*OUTPUTS-1];
    reg signed [ACC_W-1:0] neuron_biases [0:OUTPUTS-1];
    reg [INPUTS*OUTPUTS+OUTPUTS-1:0] coefficient_loaded;
    wire [LANES*STATE_W-1:0] lane_input_values;
    reg signed [GUARDED_ACCUMULATOR_BITS-1:0] lane_accumulators [0:LANES-1];
    reg calculating_row;
    reg [TERM_BITS-1:0] input_feature_index;
    reg [SLOT_BITS-1:0] output_slot;
    integer lane_index;
    wire [LANES-1:0] lane_has_output, lane_updates_enabled, accumulator_overflow, activation_overflow;
    wire signed [GUARDED_ACCUMULATOR_BITS-1:0] accumulated_product [0:LANES-1];
    wire signed [STATE_W-1:0] quantized_activation [0:LANES-1];
    integer accumulator_overflow_count, activation_overflow_count, active_lane_count;
    wire clock_enabled=!USE_STEP_ENABLE || step_enable;
    reg operand_ready;
    wire compute_cycle=calculating_row && clock_enabled && (!SYNC_INPUT || operand_ready);
    wire write_feature=compute_cycle && input_feature_index==INPUTS-1;
    assign operand_term=input_feature_index;
    assign operand_slot=output_slot;

    assign cfg_ready=!rst && !configured && !calculating_row && !resp_valid && !req_valid;
    assign req_ready=!rst && clock_enabled && configured && !calculating_row && (!resp_valid || resp_ready)
                     && !cfg_valid && !cfg_commit;

    genvar result_index;
    generate if (BANKED_OUTPUT) begin: banked_results
        reg write_bank;
        // A handoff releases the consumer's previous row and transfers the completed row.
        always @(posedge clk) begin
            if (rst) write_bank<=0;
            else if (clock_enabled && resp_valid && resp_ready) write_bank<=!write_bank;
        end
        assign resp_values=0;
        for (result_index=0;result_index<LANES;result_index=result_index+1) begin: banks
            reg [STATE_W-1:0] features [0:2**(SLOT_BITS+1)-1];
            reg [STATE_W-1:0] read_value;
            always @(posedge clk)
                if (!rst && write_feature)
                    features[{write_bank,output_slot}]<=quantized_activation[result_index];
            always @(posedge clk)
                read_value<=features[{!write_bank,feature_read_address}];
            assign feature_read_data[result_index*STATE_W +: STATE_W]=read_value;
        end
    end else begin: packed_results
    assign feature_read_data=0;
    for (result_index=0;result_index<ROW_OUTPUT_WORDS;result_index=result_index+1) begin: result_registers
        localparam integer RESULT_LANE=result_index/OUTPUTS_PER_LANE;
        localparam [SLOT_BITS-1:0] RESULT_SLOT=result_index%OUTPUTS_PER_LANE;
        reg [STATE_W-1:0] value;
        always @(posedge clk) begin
            if (rst || (req_valid && req_ready)) value<=0;
            else if (write_feature && output_slot==RESULT_SLOT)
                value<=quantized_activation[RESULT_LANE];
        end
        assign resp_values[result_index*STATE_W +: STATE_W]=value;
    end end endgenerate

    genvar input_lane, feature, cell_offset_index;
    generate if (!STREAM_INPUT) begin: captured
        reg [STATE_W-1:0] captured_features [0:CELLS*INPUTS-1];
        wire [STATE_W-1:0] selected_features [0:CELLS-1];
        always @(posedge clk) begin
            if (rst) begin
                for(integer feature_word=0;feature_word<CELLS*INPUTS;
                    feature_word=feature_word+1) captured_features[feature_word]<=0;
            end else if (req_valid && req_ready) begin
                for(integer feature_word=0;feature_word<CELLS*INPUTS;
                    feature_word=feature_word+1) captured_features[feature_word]<=req_values[feature_word*STATE_W
                    +: STATE_W];
            end
        end
        for(input_lane=0;input_lane<CELLS;input_lane=input_lane+1) begin: select_feature
            wire [INPUTS*STATE_W-1:0] cell_features;
            for(feature=0;feature<INPUTS;feature=feature+1) begin: features
                assign cell_features[feature*STATE_W +: STATE_W]=captured_features[input_lane*INPUTS+feature];
            end
            assign selected_features[input_lane]=cell_features[input_feature_index*STATE_W +: STATE_W];
        end
        for(input_lane=0;input_lane<LANES;input_lane=input_lane+1) begin: select_cell
            localparam integer FIRST_OUTPUT=input_lane*OUTPUTS_PER_LANE;
            localparam integer FIRST_CELL=FIRST_OUTPUT/OUTPUTS;
            localparam integer LAST_OUTPUT=(FIRST_OUTPUT+OUTPUTS_PER_LANE<ROW_OUTPUT_WORDS)
                ? FIRST_OUTPUT+OUTPUTS_PER_LANE-1 : ROW_OUTPUT_WORDS-1;
            localparam integer CELL_COUNT=LAST_OUTPUT/OUTPUTS-FIRST_CELL+1;
            if(CELL_COUNT>0) begin: live_lane
                localparam integer CELL_SELECT_BITS=(CELL_COUNT>1 ? $clog2(CELL_COUNT) : 1);
                wire [CELL_SELECT_BITS-1:0] cell_offset=(output_slot+FIRST_OUTPUT%OUTPUTS)/OUTPUTS;
                wire [STATE_W-1:0] lane_cells [0:CELL_COUNT-1];
                for(cell_offset_index=0;cell_offset_index<CELL_COUNT;cell_offset_index=cell_offset_index+1) begin: cells
                    assign lane_cells[cell_offset_index]=selected_features[FIRST_CELL+cell_offset_index];
                end
                assign lane_input_values[input_lane*STATE_W +: STATE_W]=lane_cells[cell_offset];
            end else begin: empty_lane
                assign lane_input_values[input_lane*STATE_W +: STATE_W]=0;
            end
        end
    end else begin: streamed
        assign lane_input_values=stream_values;
    end endgenerate

    wire signed [WEIGHT_W-1:0] shared_weight [0:2];
    wire signed [ACC_W-1:0] shared_bias [0:2];
    genvar broadcast_group;
    generate for (broadcast_group=0;broadcast_group<3;broadcast_group=broadcast_group+1) begin: broadcasts
        if (CELLS==32 && INPUTS==20 && OUTPUTS==30 && LANES==24) begin: dense_one
            wire [4:0] output_neuron=(output_slot+10*broadcast_group)%30;
            assign shared_weight[broadcast_group]=kernel_weights[output_neuron*INPUTS+input_feature_index];
            assign shared_bias[broadcast_group]=neuron_biases[output_neuron];
        end else if (broadcast_group==0 && COMMON_COEFFICIENT) begin: common
            wire [SLOT_BITS-1:0] output_neuron=output_slot%OUTPUTS;
            assign shared_weight[broadcast_group]=kernel_weights[output_neuron*INPUTS+input_feature_index];
            assign shared_bias[broadcast_group]=neuron_biases[output_neuron];
        end else begin: unused_group
            assign shared_weight[broadcast_group]=0;
            assign shared_bias[broadcast_group]=0;
        end
    end endgenerate

    genvar mac_lane;
    generate for (mac_lane=0;mac_lane<LANES;mac_lane=mac_lane+1) begin: arithmetic
        wire [DEST_BITS-1:0] output_word_index=mac_lane*OUTPUTS_PER_LANE+output_slot;
        wire [DEST_BITS-1:0] cell_index=output_word_index/OUTPUTS;
        wire [DEST_BITS-1:0] output_neuron=output_word_index%OUTPUTS;
        assign lane_has_output[mac_lane]=output_word_index<ROW_OUTPUT_WORDS;
        assign lane_updates_enabled[mac_lane]=lane_has_output[mac_lane] && (!MASK_SKIP || resp_mask[cell_index]);
        wire signed [STATE_W-1:0] selected_operand=$signed(lane_input_values[mac_lane*STATE_W +: STATE_W]);
        wire signed [STATE_W-1:0] operand=lane_updates_enabled[mac_lane] ? selected_operand : {STATE_W{1'b0}};
        wire signed [WEIGHT_W-1:0] raw_coefficient;
        wire signed [ACC_W-1:0] raw_bias;
        if (CELLS==32 && INPUTS==20 && OUTPUTS==30 && LANES==24) begin: grouped_read
            assign raw_coefficient=shared_weight[mac_lane%3];
            assign raw_bias=shared_bias[mac_lane%3];
        end else if (COMMON_COEFFICIENT) begin: broadcast_read
            assign raw_coefficient=shared_weight[0];
            assign raw_bias=shared_bias[0];
        end else begin: generic_read
            assign raw_coefficient=lane_has_output[mac_lane]
                ? kernel_weights[output_neuron*INPUTS+input_feature_index] : {WEIGHT_W{1'b0}};
            assign raw_bias=lane_has_output[mac_lane] ? neuron_biases[output_neuron] : {ACC_W{1'b0}};
        end
        wire signed [WEIGHT_W-1:0] coefficient=lane_updates_enabled[mac_lane] ? raw_coefficient : {WEIGHT_W{1'b0}};
        wire signed [PRODUCT_BITS-1:0] product=operand*coefficient;
        wire signed [GUARDED_ACCUMULATOR_BITS-1:0] extended_product={{(GUARDED_ACCUMULATOR_BITS-PRODUCT_BITS){product[PRODUCT_BITS-1]}},product};
        wire signed [ACC_W-1:0] selected_bias=lane_updates_enabled[mac_lane] ? raw_bias : {ACC_W{1'b0}};
        wire signed [GUARDED_ACCUMULATOR_BITS-1:0] extended_bias={{(GUARDED_ACCUMULATOR_BITS-ACC_W){selected_bias[ACC_W-1]}},selected_bias};
        assign accumulated_product[mac_lane]=lane_accumulators[mac_lane]+extended_product;
        wire signed [GUARDED_ACCUMULATOR_BITS-1:0] final_sum=accumulated_product[mac_lane]+extended_bias;
        assign accumulator_overflow[mac_lane]=lane_updates_enabled[mac_lane] && (final_sum>ACCUMULATOR_MAX
            || final_sum<ACCUMULATOR_MIN);
        wire signed [ACC_W-1:0] clipped_acc=final_sum>ACCUMULATOR_MAX ? ACCUMULATOR_MAX[ACC_W-1:0] :
            final_sum<ACCUMULATOR_MIN ? ACCUMULATOR_MIN[ACC_W-1:0] : final_sum[ACC_W-1:0];
        nca_round_sat #(.IN_W(ACC_W),.OUT_W(STATE_W),.SHIFT(FRACTION)) requantize (
            .value(clipped_acc),.relu(USE_RELU!=0),.result(quantized_activation[mac_lane]),
                .saturated(activation_overflow[mac_lane]));
    end endgenerate

    always @* begin
        accumulator_overflow_count=0;
        activation_overflow_count=0;
        active_lane_count=0;
        for (integer counted_lane=0;counted_lane<LANES;
            counted_lane=counted_lane+1) if (lane_updates_enabled[counted_lane]) begin
            active_lane_count=active_lane_count+1;
            accumulator_overflow_count=accumulator_overflow_count+accumulator_overflow[counted_lane];
            activation_overflow_count=activation_overflow_count+activation_overflow[counted_lane];
        end
    end

    always @(posedge clk) begin
        if (rst) begin
            operand_ready<=0;
            calculating_row<=0;
            resp_valid<=0;
            configured<=0;
            config_error<=0;
            coefficient_loaded<=0;
            input_feature_index<=0;
            output_slot<=0;
            resp_tag<=0;
            resp_mask<=0;
            issued_macs<=0;
            active_cycles<=0;
            accumulator_saturations<=0;
            output_saturations<=0;
            for (lane_index=0;lane_index<LANES;lane_index=lane_index+1) lane_accumulators[lane_index]<=0;
        end else begin
            if (SYNC_INPUT && calculating_row && clock_enabled) operand_ready<=!operand_ready;
            if (resp_valid && resp_ready && clock_enabled) resp_valid<=0;
            if (cfg_ready && cfg_valid) begin
                configured<=0;
                if (cfg_bias && cfg_addr<OUTPUTS) begin
                    neuron_biases[cfg_addr]<=cfg_data;
                    coefficient_loaded[INPUTS*OUTPUTS+cfg_addr]<=1;
                end else if (!cfg_bias && cfg_addr<INPUTS*OUTPUTS) begin
                    kernel_weights[cfg_addr]<=cfg_data[WEIGHT_W-1:0];
                    coefficient_loaded[cfg_addr]<=1;
                end else config_error<=1;
            end else if (cfg_ready && cfg_commit) begin
                configured<=&coefficient_loaded;
                if (!(&coefficient_loaded)) config_error<=1;
            end
            if (req_valid && req_ready) begin
                resp_tag<=req_tag;
                resp_mask<=req_mask;
                issued_macs<=0;
                calculating_row<=1;
                input_feature_index<=0;
                output_slot<=0;
                active_cycles<=0;
                accumulator_saturations<=0;
                output_saturations<=0;
                for (lane_index=0;lane_index<LANES;lane_index=lane_index+1) lane_accumulators[lane_index]<=0;
            end else if (compute_cycle) begin
                issued_macs<=issued_macs+active_lane_count;
                active_cycles<=active_cycles+1;
                if (input_feature_index==INPUTS-1) begin
                    accumulator_saturations<=accumulator_saturations+accumulator_overflow_count;
                    output_saturations<=output_saturations+activation_overflow_count;
                    for (lane_index=0;lane_index<LANES;lane_index=lane_index+1) begin
                        lane_accumulators[lane_index]<=0;
                    end
                    input_feature_index<=0;
                    if (output_slot==OUTPUTS_PER_LANE-1) begin calculating_row<=0;
                    resp_valid<=1;
                    end
                    else output_slot<=output_slot+1;
                end else begin
                    for (lane_index=0;lane_index<LANES;lane_index=lane_index+1)
                        if (lane_updates_enabled[lane_index]) lane_accumulators[lane_index]<=accumulated_product[lane_index];
                    input_feature_index<=input_feature_index+1;
                end
            end
        end
    end
`ifndef SYNTHESIS
    initial begin
        assert (CELLS>0 && INPUTS>0 && OUTPUTS>0 && LANES>0 && LANES<=ROW_OUTPUT_WORDS)
            else $fatal(1,"invalid row geometry");
        assert (STATE_W>=2 && WEIGHT_W>=2 && ACC_W>=PRODUCT_BITS && FRACTION>0 && FRACTION<ACC_W)
            else $fatal(1,"invalid row arithmetic widths");
        assert ((!SYNC_INPUT || STREAM_INPUT) && (!BANKED_OUTPUT || COMMON_COEFFICIENT))
            else $fatal(1,"invalid feature RAM geometry");
    end
`endif
endmodule
