// SPDX-License-Identifier: MIT
`timescale 1ns/1ps
module tb_lab_regs;
    logic s_axi_aclk = 0;
    always #5 s_axi_aclk = !s_axi_aclk;
    logic s_axi_aresetn = 0;
    logic [11:0] s_axi_awaddr, s_axi_araddr;
    logic [2:0] s_axi_awprot = 0, s_axi_arprot = 0;
    logic s_axi_awvalid = 0, s_axi_wvalid = 0, s_axi_arvalid = 0;
    logic s_axi_awready, s_axi_wready, s_axi_bvalid, s_axi_arready, s_axi_rvalid;
    logic s_axi_bready = 0, s_axi_rready = 0;
    logic [31:0] s_axi_wdata, s_axi_rdata, gpio_out;
    logic [3:0] s_axi_wstrb;
    logic [1:0] s_axi_bresp, s_axi_rresp;
    logic event_i = 0, irq;
    lab_regs dut (.*);

    // Drive at the falling edge, sample the handshake at the rising edge.
    task automatic send_aw(input logic [11:0] addr);
        @(negedge s_axi_aclk);
        s_axi_awaddr = addr;
        s_axi_awvalid = 1;
        do @(posedge s_axi_aclk); while (!s_axi_awready);
        @(negedge s_axi_aclk);
        s_axi_awvalid = 0;
    endtask

    task automatic send_w(input logic [31:0] data, input logic [3:0] strb);
        @(negedge s_axi_aclk);
        s_axi_wdata = data;
        s_axi_wstrb = strb;
        s_axi_wvalid = 1;
        do @(posedge s_axi_aclk); while (!s_axi_wready);
        @(negedge s_axi_aclk);
        s_axi_wvalid = 0;
    endtask

    task automatic send_both(input logic [11:0] addr, input logic [31:0] data,
                             input logic [3:0] strb);
        fork
            send_aw(addr);
            send_w(data, strb);
        join
    endtask

    task automatic check_b(input logic [1:0] resp);
        @(negedge s_axi_aclk);
        while (!s_axi_bvalid) @(negedge s_axi_aclk);
        repeat (3) begin
            if (s_axi_bvalid !== 1 || s_axi_bresp !== resp ||
                s_axi_awready !== 0 || s_axi_wready !== 0)
                $fatal(1, "B unstable or unexpected response %b, expected %b", s_axi_bresp, resp);
            @(negedge s_axi_aclk);
        end
        s_axi_bready = 1;
        @(negedge s_axi_aclk);
        s_axi_bready = 0;
        if (s_axi_bvalid !== 0) $fatal(1, "duplicate B response");
    endtask

    task automatic wr(input logic [11:0] addr, input logic [31:0] data,
                      input logic [3:0] strb, input logic [1:0] resp = 0);
        send_both(addr, data, strb);
        check_b(resp);
    endtask

    task automatic send_ar(input logic [11:0] addr);
        @(negedge s_axi_aclk);
        s_axi_araddr = addr;
        s_axi_arvalid = 1;
        do @(posedge s_axi_aclk); while (!s_axi_arready);
        @(negedge s_axi_aclk);
        s_axi_arvalid = 0;
    endtask

    task automatic check_r(input logic [31:0] data, input logic [1:0] resp);
        while (!s_axi_rvalid) @(negedge s_axi_aclk);
        repeat (3) begin
            if (s_axi_rvalid !== 1 || s_axi_rdata !== data ||
                s_axi_rresp !== resp || s_axi_arready !== 0)
                $fatal(1, "R got %h/%b expected %h/%b", s_axi_rdata, s_axi_rresp, data, resp);
            @(negedge s_axi_aclk);
        end
        s_axi_rready = 1;
        @(negedge s_axi_aclk);
        s_axi_rready = 0;
        if (s_axi_rvalid !== 0) $fatal(1, "duplicate R response");
    endtask

    task automatic rd(input logic [11:0] addr, input logic [31:0] data,
                      input logic [1:0] resp = 0);
        send_ar(addr);
        check_r(data, resp);
    endtask

    task automatic assert_no_b;
        repeat (3) begin
            @(negedge s_axi_aclk);
            if (s_axi_bvalid !== 0) $fatal(1, "B with only half of a write");
        end
    endtask

    initial begin
        repeat (3) @(negedge s_axi_aclk);
        s_axi_aresetn = 1;
        rd('h00, 32'h4c414231);
        rd('h04, 32'h00010000);
        rd('h08, 0);
        rd('h18, 0);

        send_aw('h10);
        assert_no_b();
        send_w(32'h12345678, 4'hf);
        check_b(0);
        send_w(32'haabbccdd, 4'b0101);
        assert_no_b();
        send_aw('h10);
        check_b(0);
        rd('h10, 32'h12bb56dd);

        wr('h1c, 32'hdeadbeef, 4'hf);
        wr('h1c, 32'h12345678, 4'b1000);
        if (gpio_out !== 32'h12adbeef) $fatal(1, "GPIO byte enables");
        rd('h1c, 32'h12adbeef);
        wr('h00, 0, 4'hf, 2); // read-only
        wr('h11, 0, 4'hf, 2); // unaligned
        rd('h110, 0, 2);       // no alias to SCRATCH
        rd('h10, 32'h12bb56dd);

        wr('h0c, 1, 4'b0010); // command byte disabled
        rd('h08, 0);
        wr('h0c, 1, 4'b0001);
        if (irq !== 0) $fatal(1, "IRQ should be masked");
        rd('h0c, 0);
        rd('h08, 1);
        rd('h14, 1);
        wr('h18, 1, 4'b0010);
        if (irq !== 0) $fatal(1, "enable ignores upper bytes");
        wr('h18, 1, 4'b0001);
        if (irq !== 1) $fatal(1, "pending must assert IRQ when enabled");
        wr('h14, 0, 4'hf);
        wr('h14, 1, 4'b0010);
        if (irq !== 1) $fatal(1, "zero or wrong byte cleared pending");

        // Hold RREADY low. A parallel write and event cannot alter this read.
        send_ar('h08);
        send_both('h0c, 1, 4'hf);
        event_i = 1; // both HW and SW events at write commit
        @(negedge s_axi_aclk);
        event_i = 0;
        check_b(0);
        check_r(1, 0);
        rd('h08, 3);

        // Simultaneous W1C and a new external event must preserve pending.
        send_both('h14, 1, 4'hf);
        event_i = 1;
        @(negedge s_axi_aclk);
        event_i = 0;
        check_b(0);
        rd('h14, 1);
        rd('h08, 4);
        wr('h14, 1, 4'hf);
        if (irq !== 0) $fatal(1, "IRQ remained asserted after W1C");

        send_aw('h10);
        s_axi_aresetn = 0; // discard a half-complete write
        repeat (2) @(negedge s_axi_aclk);
        s_axi_aresetn = 1;
        send_w(32'hfeedface, 4'hf);
        assert_no_b();
        send_aw('h1c);
        check_b(0);
        rd('h1c, 32'hfeedface);
        rd('h10, 0);
        rd('h08, 0);
        $display("PASS lab_regs: AXI channels, byte strobes, reset, response stalls and IRQ");
        $finish;
    end

    initial begin
        #20000;
        $fatal(1, "test timed out");
    end
endmodule
