 # LANTERN SIGNALS
Medium, DRX0, 100 points. Candidate RxR{s0ul_c0ld_w1th3r_06b85f}, statically verified, scoreboard pending.
Commands: file lantern_signals; readelf -SW lantern_signals; objdump -d -M intel lantern_signals.
Main checks intermediate FNV XOR 0x6e9d143c against 0xede6c641, so the xorshift validator at 0x401410 is unreachable for this data. Parent and child reverse a transport XOR (0x5a+13*i); child calls validator 0x401470. VA 0x408020 maps to file offset 0x7020. Invert subtraction of 121*i and XOR with repeating key. All 28 equations checked in Python. No rejected submission documented. Run python solver.py lantern_signals.
