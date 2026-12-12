`timescale 1ns/1ps
module tb;
    logic clk = 0, rst, valid, ready;
    logic [3:0] count;
    integer tick = 0;
    meter dut (.*);
    always #5 clk = ~clk;
    task automatic step(input logic r, v, a, input logic [3:0] want);
        @(negedge clk);
        rst = r;
        valid = v;
        ready = a;
        @(posedge clk);
        #1;
        tick = tick + 1;
        if (count !== want) begin
            $display("FAIL tick=%0d rst=%b valid=%b ready=%b count=%b",tick,r,v,a,count);
            $fatal(1, "Check the first mismatch");
        end
    endtask
    initial begin
        step(1,0,0,0);
        step(0,0,0,0);
        step(0,0,1,0);
        step(0,1,0,0);
        step(0,1,1,1);
        step(0,1,0,1);
        step(0,1,0,1);
        step(0,1,1,2);
        step(0,0,1,2);
        step(1,1,1,0);
        for (integer n = 1; n <= 17; n++) step(0,1,1,n[3:0]);
        step(0,0,0,1);
        step(1,0,0,0);
        $display("PASS meter");
        $finish;
    end
    initial #1000 $fatal(1, "No completion within 1000 ns");
endmodule
