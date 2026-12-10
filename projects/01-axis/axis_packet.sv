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
    // Задача 1. Замените заглушки источником с шагом 1 (01-source.md).
    // Задача 2. Добавьте настраиваемый шаг (02-step.md).
    assign tvalid = 1'b0;
    assign tlast  = 1'b0;
    assign tdata  = 8'h00;
endmodule
