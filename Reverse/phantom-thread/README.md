# PHANTOM THREAD
Hard reverse engineering, author DRX0, 100 points.
Static inspection: readelf -SW phantom_thread identifies executable rxcode and rxguard sections at file offsets 0x7020 and 0x70b0. Earlier analysis identified anti-debugging, FNV-1a and LCG-based runtime decryption; these details were not independently revalidated in this save operation.
The challenge-specific solver reads data at 0xa020 and reverses modular subtraction and XOR using the recovered key 0x4d5d6cb302b56f62. The extraction equation was rerun on the original binary and produced RxR{gh0st_r0t_t0mb_e8a635}, 26 bytes. Scoreboard acceptance pending. Binary not executed.
Run python solver.py phantom_thread.
Do not trust the supplied verified-flag label. No other failed attempts documented.
