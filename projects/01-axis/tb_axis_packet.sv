`timescale 1ns/1ps

module tb_axis_packet;
    logic clk = 0;
    always #5 clk = ~clk;

    logic rst_n = 0;
    logic start = 0;
    logic [7:0] first_byte = 0, length = 0;
    logic [7:0] step = 1;
    logic [7:0] tdata;
    logic tvalid, tlast;
    logic tready = 0;

    axis_packet dut (.*);
    integer packet_file;
    bit capture = 0;

    // Drive at the falling edge. Sample the bus just before the DUT updates
    // its registers at the rising edge. Each task returns at a falling edge.
    task automatic launch(input byte unsigned first, input byte unsigned count);
        start = 1;
        first_byte = first;
        length = count;
        @(negedge clk);
        start = 0;
        first_byte = 8'hEE;
        length = 0;
    endtask

    task automatic take_byte(input byte unsigned expected, input bit last,
                             input int stalls);
        for (int cycle = 0; cycle <= stalls; cycle++) begin
            tready = (cycle == stalls);
            @(posedge clk);
            if ({tvalid, tlast, tdata} !== {1'b1, last, expected})
                $fatal(1, "Expected valid=1 last=%b data=%02h, got %b %b %02h",
                       last, expected, tvalid, tlast, tdata);
            if (capture) begin
                $display("data=%02h valid=%b ready=%b last=%b", tdata, tvalid, tready, tlast);
                if (tready)
                    $fwrite(packet_file, "%c", tdata);
            end
            @(negedge clk);
        end
        tready = 0;
    endtask

    task automatic check_idle;
        tready = 1;
        @(posedge clk);
        if ({tvalid, tlast} !== 2'b00)
            $fatal(1, "Expected an idle source");
        @(negedge clk);
        tready = 0;
    endtask

    initial begin
        repeat (2) @(negedge clk);
        rst_n = 1;
        launch(8'h41, 0);
        check_idle();

        packet_file = $fopen("packet.tmp", "wb");
        if (!packet_file)
            $fatal(1, "Cannot write packet.tmp");
        capture = 1;
        launch(8'h41, 4);
        take_byte(8'h41, 0, 1);
        take_byte(8'h42, 0, 0);
        take_byte(8'h43, 0, 0);
        take_byte(8'h44, 1, 3);
        capture = 0;
        $fclose(packet_file);
        check_idle();

        launch(8'hFE, 3);
        take_byte(8'hFE, 0, 0);
        launch(8'hAA, 1);  // Busy and stalled. The active packet wins.
        take_byte(8'hFF, 0, 2);
        take_byte(8'h00, 1, 0);
        check_idle();

        launch(8'h31, 5);
        take_byte(8'h31, 0, 0);
        rst_n = 0;        // Discard the remainder during a stall.
        @(negedge clk);
        rst_n = 1;
        check_idle();
        launch(8'h5A, 1);
        take_byte(8'h5A, 1, 2);
        check_idle();

        launch(8'h00, 255);
        for (int index = 0; index < 255; index++)
            take_byte(index[7:0], index == 254, 0);
        check_idle();

        launch(8'h12, 1);
        start = 1;         // A fresh command coincides with the last transfer.
        length = 2;
        take_byte(8'h12, 1, 0);
        start = 0;
        check_idle();

        if ($test$plusargs("CHECK_STEP")) begin
            step = 3;
            launch(8'hFE, 3);
            step = 1;
            take_byte(8'hFE, 0, 0);
            take_byte(8'h01, 0, 2);
            take_byte(8'h04, 1, 0);
            check_idle();
            step = 0;
            launch(8'h7E, 2);
            step = 8'hFF;
            take_byte(8'h7E, 0, 0);
            take_byte(8'h7E, 1, 1);
            check_idle();
            $display("PASS step");
        end

        $display("PASS axis_packet");
        $finish;
    end
endmodule
