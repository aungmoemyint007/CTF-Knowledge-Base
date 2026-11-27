# PUPPETEER
Hard reverse engineering, DRX0, 100 points.
## Verification
User confirmed scoreboard acceptance of RxR{cl4w_sc7th3_4ltar_1a8ea6}.
## Failed attempt
Xorshift32 extraction from offset 0x8140 with seed 0xc8b7d79c yielded RxR{bl00d_p4ss1ng_v31l_a533f3}, rejected by scoreboard. A readable flag is not sufficient evidence.
## Successful method
Earlier analysis identified an alternative validation path associated with ptrace and INT3. Recover data at file offset 0x9020, length at relative offset 16, and reverse modular subtraction and XOR using key 0x210002366a63c01c. Run python solver.py puppeteer.
Control-flow interpretation is recorded from prior analysis; it was not independently revalidated during this save. Revised solver wrapper has not been separately tested.
