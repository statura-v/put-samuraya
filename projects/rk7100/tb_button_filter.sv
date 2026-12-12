// B03. Drive the raw button on the falling edge, sample after each rising edge.
// The learner supplies button_filter.v. No board or vendor simulation IP needed.
`timescale 1ns/1ps
module tb_button_filter;
    localparam int WAIT_CYCLES = 2_000_000;  // 40 ms at 50 MHz
    localparam int SYNC_MARGIN = 8;
    logic clk = 0;
    logic button = 1;
    wire filtered;

    always #10 clk = ~clk;
    button_filter dut (.i_clk(clk), .i_button(button), .o_button(filtered));

    task automatic hold_level(input bit level, input int cycles, input bit expected);
        button = level;
        repeat (cycles) begin
            @(negedge clk);
            if (filtered !== expected)
                $fatal(1, "At %0t: input=%b, expected output=%b, got %b",
                       $time, level, expected, filtered);
        end
    endtask

    task automatic check_transition(input bit level);
        hold_level(level, WAIT_CYCLES - 1, !level);
        for (int extra = 0; extra <= SYNC_MARGIN; extra++) begin
            @(negedge clk);
            if (filtered === level) begin
                $display("Output %b after %0d clocks", level, WAIT_CYCLES + extra);
                return;
            end
        end
        $fatal(1, "No transition to %b after 40 ms and synchronization", level);
    endtask

    initial begin
        $timeformat(-9, 0, " ns", 1);
        @(negedge clk);
        hold_level(1, 5, 1);
        hold_level(0, 15_000, 1);  // 300 us
        hold_level(1, 500, 1);
        check_transition(0);
        hold_level(0, 32, 0);
        // Bounce on release as well. Each change restarts the stability interval.
        hold_level(1, 20_000, 0);
        hold_level(0, 100, 0);
        hold_level(1, 40_000, 0);
        hold_level(0, 200, 0);
        check_transition(1);
        hold_level(1, 32, 1);
        $display("PASS button_filter");
        $finish;
    end
endmodule
