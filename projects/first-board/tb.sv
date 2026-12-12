`timescale 1ns/1ps
module tb;
    logic clk = 0, rst = 1, valid = 0, ready = 0;
    logic [3:0] count;
    integer tick = 0;
    meter dut (.*);
    always #5 clk = ~clk;
    task automatic step(input logic r, v, a, input logic [3:0] want);
        logic [3:0] before_edge;
        @(negedge clk);
        before_edge = count;
        rst = r;
        valid = v;
        ready = a;
        // Reset is synchronous. Input changes alone must not change count.
        #1;
        if (count !== before_edge) begin
            $display("FAIL before tick=%0d rst=%b valid=%b ready=%b expected=%b got=%b",
                     tick+1, r, v, a, before_edge, count);
            $fatal(1, "Output changed before the rising edge");
        end
        @(posedge clk);
        #1;
        tick = tick + 1;
        if (count !== want) begin
            $display("FAIL tick=%0d rst=%b valid=%b ready=%b expected=%b got=%b",
                     tick,r,v,a,want,count);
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
        for (integer n = 1; n <= 15; n++) step(0,1,1,n[3:0]);
        step(0,1,0,15); // Full count, no transfer: defer wrap.
        step(0,1,1,0);
        step(0,1,1,1);
        step(0,0,0,1);
        step(1,1,0,0); // Reset during a stall.
        step(1,0,1,0);
        step(0,1,1,1);
        step(0,1,1,2);
        step(0,0,0,2);
        step(1,0,0,0);
        $display("PASS meter");
        $finish;
    end
    initial #1000 $fatal(1, "No completion within 1000 ns");
endmodule
