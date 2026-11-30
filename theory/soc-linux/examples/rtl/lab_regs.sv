// SPDX-License-Identifier: MIT
`timescale 1ns/1ps
module lab_regs #(
    parameter int ADDR_WIDTH = 12
) (
    input  logic                  s_axi_aclk,
    input  logic                  s_axi_aresetn,
    input  logic [ADDR_WIDTH-1:0] s_axi_awaddr,
    input  logic [2:0]            s_axi_awprot,
    input  logic                  s_axi_awvalid,
    output logic                  s_axi_awready,
    input  logic [31:0]           s_axi_wdata,
    input  logic [3:0]            s_axi_wstrb,
    input  logic                  s_axi_wvalid,
    output logic                  s_axi_wready,
    output logic [1:0]            s_axi_bresp,
    output logic                  s_axi_bvalid,
    input  logic                  s_axi_bready,
    input  logic [ADDR_WIDTH-1:0] s_axi_araddr,
    input  logic [2:0]            s_axi_arprot,
    input  logic                  s_axi_arvalid,
    output logic                  s_axi_arready,
    output logic [31:0]           s_axi_rdata,
    output logic [1:0]            s_axi_rresp,
    output logic                  s_axi_rvalid,
    input  logic                  s_axi_rready,
    input  logic                  event_i, // one event per sampled high cycle
    output logic                  irq,
    output logic [31:0]           gpio_out
);
    localparam logic [ADDR_WIDTH-1:0]
        ID = 'h00, VERSION = 'h04, COUNT = 'h08, CONTROL = 'h0c,
        SCRATCH = 'h10, IRQ_PENDING = 'h14, IRQ_ENABLE = 'h18, GPIO_OUT = 'h1c;
    localparam logic [1:0] OKAY = 2'b00, SLVERR = 2'b10;

    logic aw_full, w_full;
    logic [ADDR_WIDTH-1:0] aw_addr;
    logic [31:0] w_data;
    logic [3:0] w_strb;
    logic [31:0] scratch, event_count;
    logic pending, enabled;

    assign s_axi_awready = !aw_full && !s_axi_bvalid;
    assign s_axi_wready  = !w_full && !s_axi_bvalid;
    assign s_axi_arready = !s_axi_rvalid;
    assign irq = pending && enabled;

    wire commit = aw_full && w_full;
    wire sw_event = commit && aw_addr == CONTROL && w_strb[0] && w_data[0];
    wire ack = commit && aw_addr == IRQ_PENDING && w_strb[0] && w_data[0];

    function automatic logic [31:0] merge_bytes(
        input logic [31:0] prior, data, input logic [3:0] strobe
    );
        logic [31:0] merged;
        merged = prior;
        for (int i = 0; i < 4; i++)
            if (strobe[i])
                merged[8*i +: 8] = data[8*i +: 8];
        return merged;
    endfunction

    always_ff @(posedge s_axi_aclk) begin
        if (!s_axi_aresetn) begin
            aw_full <= 0;
            w_full <= 0;
            s_axi_bvalid <= 0;
            s_axi_bresp <= OKAY;
            scratch <= 0;
            gpio_out <= 0;
            enabled <= 0;
            pending <= 0;
            event_count <= 0;
        end else begin
            if (s_axi_awvalid && s_axi_awready) begin
                aw_addr <= s_axi_awaddr;
                aw_full <= 1;
            end
            if (s_axi_wvalid && s_axi_wready) begin
                w_data <= s_axi_wdata;
                w_strb <= s_axi_wstrb;
                w_full <= 1;
            end
            if (s_axi_bvalid && s_axi_bready)
                s_axi_bvalid <= 0;
            if (commit) begin
                aw_full <= 0;
                w_full <= 0;
                s_axi_bvalid <= 1;
                s_axi_bresp <= OKAY;
                case (aw_addr)
                    CONTROL, IRQ_PENDING: ; // decoded as pulses above
                    SCRATCH: scratch <= merge_bytes(scratch, w_data, w_strb);
                    IRQ_ENABLE: if (w_strb[0]) enabled <= w_data[0];
                    GPIO_OUT: gpio_out <= merge_bytes(gpio_out, w_data, w_strb);
                    default: s_axi_bresp <= SLVERR;
                endcase
            end
            if (event_i || sw_event) begin
                event_count <= event_count + {31'b0, event_i} + {31'b0, sw_event};
                pending <= 1; // a simultaneous new event wins over W1C
            end else if (ack) begin
                pending <= 0;
            end
        end
    end

    // AR samples a snapshot. RDATA/RRESP stay stable until the R handshake.
    always_ff @(posedge s_axi_aclk) begin
        if (!s_axi_aresetn) begin
            s_axi_rvalid <= 0;
            s_axi_rdata <= 0;
            s_axi_rresp <= OKAY;
        end else begin
            if (s_axi_rvalid && s_axi_rready)
                s_axi_rvalid <= 0;
            if (s_axi_arvalid && s_axi_arready) begin
                s_axi_rvalid <= 1;
                s_axi_rresp <= OKAY;
                case (s_axi_araddr)
                    ID: s_axi_rdata <= 32'h4c414231;
                    VERSION: s_axi_rdata <= 32'h00010000;
                    COUNT: s_axi_rdata <= event_count;
                    CONTROL: s_axi_rdata <= 0;
                    SCRATCH: s_axi_rdata <= scratch;
                    IRQ_PENDING: s_axi_rdata <= {31'b0, pending};
                    IRQ_ENABLE: s_axi_rdata <= {31'b0, enabled};
                    GPIO_OUT: s_axi_rdata <= gpio_out;
                    default: begin
                        s_axi_rdata <= 0;
                        s_axi_rresp <= SLVERR;
                    end
                endcase
            end
        end
    end
endmodule
