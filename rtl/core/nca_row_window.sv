module nca_row_window #(
 parameter integer STATE_W=32, BANKS=4, COLS=32, CHANNELS=6,
 parameter integer BEATS=COLS/BANKS, BEAT_W=$clog2(BEATS)
)(
 input wire clk,rst,clear,
 input wire load_valid,
 input wire [4:0] load_row,
 input wire [BEAT_W-1:0] load_beat,
 input wire [BANKS*CHANNELS*STATE_W-1:0] load_data,
 input wire [4:0] center_row,
 input wire [31:0] term,
 output wire [COLS*STATE_W-1:0] operands,
 output reg ready
);

 reg [4:0] buffered_row_numbers[0:2];
 reg [2:0] buffered_row_valid;
 wire [1:0] load_slot=load_row%3;
 integer buffer_slot;
 always @(posedge clk) begin
  if(rst || clear) begin
   buffered_row_valid<=0;
   for(buffer_slot=0;buffer_slot<3;buffer_slot=buffer_slot+1) buffered_row_numbers[buffer_slot]<=0;
  end else if(load_valid) begin
   buffered_row_numbers[load_slot]<=load_row;
   if(load_beat==0) buffered_row_valid[load_slot]<=0;
   if(load_beat==BEATS-1) buffered_row_valid[load_slot]<=1;
  end
 end

 wire [5:0] feature_index=term[5:0];
 wire [1:0] row_offset=feature_index/18;
 wire [1:0] column_offset=(feature_index/6)%3;
 wire [2:0] neighbor_channel=feature_index%6;
 wire [5:0] neighbor_row={1'b0,center_row}+{4'b0,row_offset}-6'd1;
 wire [1:0] neighbor_slot=neighbor_row[4:0]%3;
 always @* begin
  ready=1;
  for(integer required_row=0;required_row<32;required_row=required_row+1)
   if(required_row+1>=center_row && required_row<=center_row+1)
    if(!buffered_row_valid[required_row%3] || buffered_row_numbers[required_row%3]!=required_row) ready=0;
 end
 wire [STATE_W-1:0] selected_values [0:COLS-1];
 genvar grid_column, row_slot;
 generate for(grid_column=0;grid_column<COLS;grid_column=grid_column+1) begin: columns
  wire [STATE_W-1:0] left_value,right_value;
  wire [STATE_W-1:0] row_values [0:2];
  for(row_slot=0;row_slot<3;row_slot=row_slot+1) begin: rows
   reg [CHANNELS*STATE_W-1:0] cell_values;
   always @(posedge clk)
    if(!rst && !clear && load_valid && load_slot==row_slot && load_beat==grid_column/BANKS)
     cell_values<=load_data[(grid_column%BANKS)*CHANNELS*STATE_W +: CHANNELS*STATE_W];
   assign row_values[row_slot]=cell_values[neighbor_channel*STATE_W +: STATE_W];
  end
  assign selected_values[grid_column]=row_values[neighbor_slot];
  if(grid_column==0) assign left_value=0;
  else assign left_value=selected_values[grid_column-1];
  if(grid_column==COLS-1) assign right_value=0;
  else assign right_value=selected_values[grid_column+1];
  assign operands[grid_column*STATE_W +: STATE_W]=
   neighbor_row[5] || term>=54 ? {STATE_W{1'b0}} :
   column_offset==0 ? left_value : column_offset==1 ? selected_values[grid_column] : right_value;
 end endgenerate
`ifndef SYNTHESIS
 always @(posedge clk) if(!rst && load_valid) begin
  assert(!clear) else $fatal(1,"row load during invalidate");
  if(load_beat!=0) assert(buffered_row_numbers[load_slot]==load_row)
   else $fatal(1,"unordered row load");
 end
`endif
endmodule
