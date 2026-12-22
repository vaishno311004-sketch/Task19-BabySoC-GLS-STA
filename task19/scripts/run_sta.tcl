read_liberty $::env(CORNER_LIB)
read_liberty task19/lib/avsdpll.lib
read_liberty task19/lib/avsddac.lib

read_verilog output/synth/vsdbabysoc.synth.v
link_design vsdbabysoc

set_units -time ns
read_sdc $::env(SDC_FILE)

puts "===== CLOCK INFORMATION ====="
report_clock_properties [all_clocks]

puts "===== WORST SETUP PATH ====="
report_checks -path_delay max -digits 4

puts "===== WORST HOLD PATH ====="
report_checks -path_delay min -digits 4

puts "===== WORST SLACK ====="
report_worst_slack -digits 4

puts "===== WNS ====="
report_wns -digits 4

puts "===== TNS ====="
report_tns -digits 4

exit
