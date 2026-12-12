`timescale 1ns/1ps
module meter (
    input logic clk, rst, valid, ready,
    output logic [3:0] count
);
    // Замените заглушку. Условия и команда запуска в README.md.
    always_ff @(posedge clk) begin
        count <= 4'd0;
    end
endmodule
