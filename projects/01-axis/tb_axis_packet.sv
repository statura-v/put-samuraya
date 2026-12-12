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
        @(posedge clk);
        if ({tvalid, tlast} !== 2'b00)
            $fatal(1, "Expected an idle source on the launch edge");
        @(negedge clk);
        start = 0;
        first_byte = 8'hEE;
        length = 0;
    endtask

    task automatic check_word(input byte unsigned expected, input bit last,
                              input bit ready);
        tready = ready;
        @(posedge clk);
        if ({tvalid, tlast, tdata} !== {1'b1, last, expected})
            $fatal(1, "Expected valid=1 last=%b data=%02h, got %b %b %02h (ready=%b)",
                   last, expected, tvalid, tlast, tdata, tready);
        if (capture) begin
            $display("data=%02h valid=%b ready=%b last=%b", tdata, tvalid, tready, tlast);
            if (tready)
                $fwrite(packet_file, "%c", tdata);
        end
        @(negedge clk);
        tready = 0;
    endtask

    task automatic take_byte(input byte unsigned expected, input bit last,
                             input int stalls);
        repeat (stalls) check_word(expected, last, 0);
        check_word(expected, last, 1);
    endtask

    task automatic check_idle(input bit ready = 1);
        tready = ready;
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
        start = 1;
        first_byte = 8'hAA;
        length = 1;
        check_word(8'hFF, 0, 0);  // Ignore a command while stalled.
        start = 0;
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

        // A ready receiver must not consume a byte on the launch edge.
        tready = 1;
        launch(8'h9B, 3);
        start = 1;
        first_byte = 8'h20;
        length = 7;
        take_byte(8'h9B, 0, 0);  // Ignore a command during a transfer.
        start = 0;
        take_byte(8'h9C, 0, 1);
        take_byte(8'h9D, 1, 0);
        launch(8'hA0, 1);        // First idle edge after the last transfer.
        take_byte(8'hA0, 1, 0);
        check_idle();

        // Reset wins over both the stalled last word and a new command.
        launch(8'hC0, 2);
        take_byte(8'hC0, 0, 0);
        check_word(8'hC1, 1, 0);
        rst_n = 0;
        start = 1;
        first_byte = 8'hBB;
        length = 4;
        tready = 0;       // Only reset can discard the stalled word.
        @(negedge clk);
        rst_n = 1;
        start = 0;
        check_idle();
        rst_n = 0;
        launch(8'hBB, 4);        // A command during reset in idle is lost too.
        rst_n = 1;
        check_idle();

        // A ready receiver cannot turn a zero-length command into a packet.
        tready = 1;
        launch(8'hD1, 0);
        check_idle(0);
        check_idle();

        // Drop a partially transferred packet even if the receiver is ready.
        launch(8'h48, 4);
        take_byte(8'h48, 0, 0);
        rst_n = 0;
        tready = 1;
        @(negedge clk);
        rst_n = 1;
        check_idle(0);

        // An idle source also clears its flags when ready falls after TLAST.
        launch(8'hE1, 2);
        take_byte(8'hE1, 0, 0);
        take_byte(8'hE2, 1, 0);
        check_idle(0);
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

            step = 8'hFF;
            launch(8'h01, 4);
            step = 8'h80;
            take_byte(8'h01, 0, 2);
            take_byte(8'h00, 0, 0);
            step = 0;
            take_byte(8'hFF, 0, 1);
            take_byte(8'hFE, 1, 2);
            step = 8'h80;
            launch(8'h55, 3);
            step = 7;
            take_byte(8'h55, 0, 0);
            take_byte(8'hD5, 0, 0);
            take_byte(8'h55, 1, 1);
            check_idle();

            // A rejected command must not overwrite the step of an active packet.
            step = 8'h25;
            launch(8'hE8, 3);
            first_byte = 8'h11;
            length = 2;
            step = 8'h06;
            start = 1;
            check_word(8'hE8, 0, 0);
            start = 0;
            take_byte(8'hE8, 0, 0);
            take_byte(8'h0D, 0, 0);
            take_byte(8'h32, 1, 1);
            check_idle(0);

            // Check every possible step, including bits absent in small examples.
            for (int delta = 0; delta < 256; delta++) begin
                step = delta[7:0];
                launch(8'hA6, 2);
                step = ~step;
                take_byte(8'hA6, 0, 0);
                take_byte(8'hA6 + delta[7:0], 1, 0);
            end
            check_idle();
            $display("PASS step");
        end

        $display("PASS axis_packet");
        $finish;
    end
endmodule
