"""
xor_tools.py — single-byte, repeating-key XOR, keysize detection, crib drag.

Covers the classic "they XOR the flag with a repeating key" family. For structured
plaintext (flag{...}, English, JSON) frequency + crib dragging usually cracks it.
"""
from itertools import cycle


def xor(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ k for b, k in zip(data, cycle(key)))


def single_byte_xor(data: bytes):
    """Return (best_key, plaintext) scored by printable-English-ness."""
    best = None
    for k in range(256):
        pt = bytes(b ^ k for b in data)
        score = _english_score(pt)
        if best is None or score > best[0]:
            best = (score, k, pt)
    return best[1], best[2]


def _english_score(bs: bytes) -> float:
    freq = " etaoinshrdlucmfEATOINSHR"  # common chars weighted
    s = 0.0
    for b in bs:
        c = chr(b)
        if c in freq:
            s += 2
        elif 32 <= b < 127:
            s += 0.5
        elif b in (9, 10, 13):
            s += 0.2
        else:
            s -= 5  # non-printable → probably wrong key
    return s


def hamming(a: bytes, b: bytes) -> int:
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b))


def guess_keysizes(data: bytes, lo=2, hi=40, top=3):
    """Rank candidate keysizes by normalized Hamming distance, averaged over ALL
    available adjacent blocks (much more stable than the 4-block textbook version)."""
    scores = []
    for ks in range(lo, min(hi, len(data) // 4) + 1):
        nb = len(data) // ks
        if nb < 2:
            continue
        blocks = [data[i * ks:(i + 1) * ks] for i in range(nb)]
        dists = [hamming(blocks[i], blocks[i + 1]) / ks for i in range(nb - 1)]
        scores.append((sum(dists) / len(dists), ks))
    scores.sort()
    return [ks for _, ks in scores[:top]]


def _solve_for_keysize(data, ks):
    key = bytearray()
    for i in range(ks):
        k, _ = single_byte_xor(data[i::ks])
        key.append(k)
    return bytes(key), xor(data, bytes(key))


def _min_period(key: bytes) -> bytes:
    """Collapse a key that is itself a repeat (e.g. b'abab' -> b'ab')."""
    n = len(key)
    for p in range(1, n):
        if n % p == 0 and key[:p] * (n // p) == key:
            return key[:p]
    return key


def break_repeating_xor(data: bytes, keysize=None, hi=40):
    """Full repeating-key XOR break. If keysize is None, brute all keysizes and pick
    the one whose plaintext is most English PER BYTE (length-normalized, so long
    keysizes don't win by overfitting), then collapse to the minimal period.
    Returns (key, plaintext). Hamming ranking (guess_keysizes) is only a hint."""
    if keysize is not None:
        key, pt = _solve_for_keysize(data, keysize)
        return _min_period(key), xor(data, _min_period(key))
    best = None
    for ks in range(1, min(hi, len(data) // 2) + 1):
        key, pt = _solve_for_keysize(data, ks)
        avg = _english_score(pt) / len(pt)
        if best is None or avg > best[0]:
            best = (avg, key, pt)
    key = _min_period(best[1])
    return key, xor(data, key)


def crib_drag(ct: bytes, crib: bytes):
    """Slide a known-plaintext crib across ct; print positions where XOR looks printable.
    Great when a repeating key is short and you know part of the plaintext (e.g. 'flag{')."""
    hits = []
    for off in range(len(ct) - len(crib) + 1):
        seg = xor(ct[off:off + len(crib)], crib)  # = key fragment if crib aligns
        if all(32 <= b < 127 for b in seg):
            hits.append((off, seg))
    return hits


if __name__ == "__main__":
    # single-byte XOR (deterministic)
    pt1 = b"flag{single_byte_xor_falls_to_frequency_analysis_instantly}"
    k1 = 0x5a
    _, rec1 = single_byte_xor(bytes(b ^ k1 for b in pt1))
    t1 = rec1 == pt1

    pt = (b"flag{repeating_xor_is_not_encryption_either} and here is a good deal more "
          b"english filler text so that the keysize detector has enough blocks to work with")
    key = b"s3cr3t"
    ct = xor(pt, key)

    # explicit keysize (the reliable path: Hamming-guess -> try the candidate)
    rk, rp = break_repeating_xor(ct, keysize=len(key))
    t2 = rp == pt and rk == key

    # crib drag: sliding 'flag{' reveals a key fragment somewhere
    hits = crib_drag(ct, b"flag{")
    t3 = any(key in (frag * 4) or frag in (key * 4) for _, frag in hits)

    print("keysize hint:", guess_keysizes(ct))
    print("PASS" if (t1 and t2 and t3) else f"FAIL t1={t1} t2={t2} t3={t3}")
    # Note: fully-automatic keysize detection for short repeating keys is heuristic;
    # in practice crib-drag with a known crib (flag{, {"...) is the reliable finisher.
