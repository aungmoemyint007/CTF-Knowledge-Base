# Mixed Base32 and Base64

Challenge: Base6432.txt (official title unknown). Category: encoding; difficulty estimated easy.

## Evidence and methodology
Input: 144 bytes after stripping whitespace. Alphabet A-Z and 2-7, suffix ===, consistent with Base32. Strict Base32 decode produced 88 bytes of Base64 text. Three strict Base64 decodes yielded successively smaller payloads. Flag: `ucsyctf{d0ube_3ncrypt!on_!5_ea5y!}`. Actual Python execution recovered flag and re-encoding three times with Base64 then once with Base32 exactly matched stripped original. Platform acceptance unknown.

## Commands
```bash
base32 -d Base6432.txt | base64 -d | base64 -d | base64 -d
python3 Solver-Scripts/solve_mixed_base.py Base6432.txt
```

## Reusable technique
Identify outer alphabet and padding, decode one layer at a time, reclassify each output. Base32 and Base64 alphabets overlap; alphabet alone is not proof. Use strict decoders and round-trip verification. Base encoding is not encryption. Related: nested Base64, magic-byte detection. No failed decoding attempts observed; assuming all layers use the same alphabet is a potential pitfall. Raw input not committed.
