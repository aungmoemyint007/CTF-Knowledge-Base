 # GRAVE DIGGER
Medium, DRX0. Candidate RxR{4byss_s0ul_gr1m_54a428}, extracted in Python; scoreboard pending.
Commands: file grave_digger; readelf -SW grave_digger; objdump -d -M intel --start-address=0x401030 --stop-address=0x401446 grave_digger.
Main checks TracerPid, setting XOR mask 0x5c when traced, zero otherwise. Intermediate FNV XOR 0xd3ff5e2a differs from 0xede6c641, selecting validator 0x4013b0 rather than 0x401330. VA 0x409020 maps to file offset 0x8020. Key 0xb65e547a3f81a001, multiplier 23, length 27. No rejected submission documented. Run python solver.py grave_digger.
