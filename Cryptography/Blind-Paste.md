# Blind Paste

[OpenPandora HVM handout](https://ctf.openpandora.tech/hvm/handout/blind-paste) · Cryptography · 50 points

Private practice notes. Each team receives a different artifact. The original ZIP and flag are omitted.

ZIP SHA-256 `7d78c2f76252793de4a00203d1f010a24ae02d1c55b0741eae96b5ca35ea997a`

## Evidence and lessons

Decode token.txt as strict Base64. Uppercase letters, digits and triple padding suggest Base32. Its output is even-length hex beginning 48564d7b. Decode hex and reverse all three transforms to reproduce the trimmed token. Alphabet overlap can mislead automatic decoders. The shell attempt lacked xxd, so Python bytes.fromhex handled the last step.

## Reproduce

Run the [Python 3 solver](../Solver-Scripts/hvm_blind_paste.py) from the repository root.

```sh
python Solver-Scripts/hvm_blind_paste.py blind-paste.zip
```

The supplied ZIP yielded one HVM flag with 24 hexadecimal characters. Verified offline. Scoreboard acceptance is unknown.
