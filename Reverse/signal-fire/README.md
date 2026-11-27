# SIGNAL FIRE
Medium, DRX0, 100 points. Static stripped x86-64 ELF.
Commands: file signal_fire; readelf -SW signal_fire; objdump -d -M intel signal_fire.
Main registers signal handlers at 0x401300 and 0x401370 for signals 10 and 12. Both implement equivalent byte checks. Data VA 0x408020 maps to file offset 0x7020. Key 0xb1b7509a1e72f546, multiplier +5, length byte 28. The alternate branch at 0x401140 is not taken: final pre-multiply FNV XOR is 0x7708f22e, not 0xede6c641. Recovered RxR{cur53_4ltar_r1t3_116f3e}; all 28 byte equations verified in Python. Scoreboard pending. No binary execution. No rejected candidate documented. Run python solver.py signal_fire. Wrapper not separately tested.
