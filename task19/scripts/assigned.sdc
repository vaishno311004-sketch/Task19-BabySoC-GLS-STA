create_clock [get_pins {pll/CLK}] -name clk -period 13.25

set_clock_uncertainty -setup 0.25 [get_clocks clk]

set_clock_uncertainty -hold 0.02 [get_clocks clk]
