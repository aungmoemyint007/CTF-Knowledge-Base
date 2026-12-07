# The ER Card

[OpenPandora HVM handout](https://ctf.openpandora.tech/hvm/handout/er-card) · Forensics · 100 points

Private practice notes. Each team receives a different artifact. The original ZIP and flag are omitted.

ZIP SHA-256 `523b8f4a6de0ab2324700be8886a5969f4b76b21394118de3d2ec057e2b611cd`

## Evidence and lessons

Install Pillow with `python -m pip install Pillow`. Read the first row of the original PNG left to right. Interleaved RGB bits gave noise. Separate the channels and pack parity bits most significant first. Red starts with 001d in hex, a big-endian length of 29 bytes. Pixels 16 through 247 contain the payload. Ignore trailing noise. Check length bounds and flag syntax because random parity can resemble text. Blur reversal was unnecessary.

## Reproduce

Run the [Python 3 solver](../Solver-Scripts/hvm_er_card.py) from the repository root.

```sh
python Solver-Scripts/hvm_er_card.py er-card.zip
```

The supplied ZIP yielded one HVM flag with 24 hexadecimal characters. Verified offline. Scoreboard acceptance is unknown.
