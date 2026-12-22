read_liberty /home/vidyashree/open_pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ff_n40C_1v65.lib

read_liberty task19/lib/avsdpll.lib
read_liberty task19/lib/avsddac.lib

read_verilog output/synth/vsdbabysoc.synth.v
link_design vsdbabysoc

set_units -time ns
read_sdc task19/scripts/assigned.sdc

puts "===== WORST SETUP PATH ====="

report_checks -path_delay max \
-fields {slew cap input_pins fanout} \
-digits 4

puts "===== WORST HOLD PATH ====="

report_checks -path_delay min \
-fields {slew cap input_pins fanout} \
-digits 4

exit
