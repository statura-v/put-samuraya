`timescale 1ns/1ps

module axis_packet (
    input  logic       clk,
    input  logic       rst_n,
    input  logic       start,
    input  logic [7:0] first_byte,
    input  logic [7:0] length,
    output logic [7:0] tdata,
    output logic       tvalid,
    input  logic       tready,
    output logic       tlast
);
    logic [7:0] bytes_left;

    assign tvalid = (bytes_left != 8'd0);
    assign tlast  = (bytes_left == 8'd1);

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            bytes_left <= 8'd0;
            tdata      <= 8'd0;
        end else if (tvalid && tready) begin
            bytes_left <= bytes_left - 8'd1;
            tdata      <= tdata + 8'd1;
        end else if (!tvalid && start) begin
            bytes_left <= length;
            tdata      <= first_byte;
        end
    end
endmodule
