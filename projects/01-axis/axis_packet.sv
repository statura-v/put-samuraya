`timescale 1ns/1ps

module axis_packet (
    input  logic       clk,
    input  logic       rst_n,
    input  logic       start,
    input  logic [7:0] first_byte,
    input  logic [7:0] length,
    input  logic [7:0] step,
    output logic [7:0] tdata,
    output logic       tvalid,
    input  logic       tready,
    output logic       tlast
);
    // Занятие 1. Замени эти заглушки своим источником пакетов с шагом 1.
    // Занятие 2. Реализуй изменение шага по контракту в README.
    assign tvalid = 1'b0;
    assign tlast  = 1'b0;
    assign tdata  = 8'h00;
endmodule
