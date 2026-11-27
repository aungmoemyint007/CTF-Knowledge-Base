# ONLY HUMAN??! — DFIR
Medium, 100 points, author Nova0x. Hint: "sorry i cant see!"

## Evidence and verification
transmission.wav: mono PCM16, 44100 Hz, 617400 PCM bytes (7 seconds). The data marker is at byte 117; payload begins at 125. The odd-sized LIST chunk lacks expected padding. ICMT contains the rejected decoy RxR{str1ngs_w0nt_s4v3_y0u}. The supplied "verified flag" text is not evidence.
Spectrogram inspection reveals candidate RxR{s33_w1th_y0ur_3y3s} (see with your eyes). Visually supported; scoreboard acceptance unconfirmed.

## Reproduction
Run file transmission.wav and strings transmission.wav for triage, then install numpy and matplotlib and run python spectrogram_solver.py transmission.wav. Inspect the 2700–5300 Hz plot, especially 1–5.95 seconds. Do not submit metadata strings without corroboration.

## Failed paths
Metadata-only extraction yielded a rejected decoy. Standard WAV parsing can fail on missing RIFF padding; inspect chunk boundaries before recovering raw PCM.
