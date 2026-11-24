"""
mt19937_untemper.py — clone Python's random from 624 CONSECUTIVE full 32-bit outputs.

Use this (not the GF(2) recover) when you can read 624 back-to-back full outputs, e.g.
  [random.getrandbits(32) for _ in range(624)]
It inverts the tempering to reconstruct the state array directly — instant, no linalg.

If you only have TRUNCATED outputs (getrandbits(k<32), random(), choices), or the 624
outputs are not consecutive/full, use mt19937_recover.py instead.

Note: random.getrandbits(32) returns one full MT word tempered. random.getrandbits(k) for
k<32 returns the TOP k bits (>> (32-k))? No — CPython genrand for k bits takes the top k of
one word: result = genrand_uint32() >> (32-k). So getrandbits(32) == full word (use here);
getrandbits(k<32) is truncated (use recover). random() uses TWO words (27+26 bits).
"""
import random


def _undo_right(y, shift):
    result = y
    for _ in range(32 // shift + 1):
        result = y ^ (result >> shift)
    return result & 0xFFFFFFFF


def _undo_left(y, shift, mask):
    result = y
    for _ in range(32 // shift + 1):
        result = y ^ ((result << shift) & mask)
    return result & 0xFFFFFFFF


def untemper(y):
    y = _undo_right(y, 18)
    y = _undo_left(y, 15, 0xefc60000)
    y = _undo_left(y, 7, 0x9d2c5680)
    y = _undo_right(y, 11)
    return y & 0xFFFFFFFF


def clone_from_outputs(words):
    """words: list of >=624 consecutive full 32-bit outputs (getrandbits(32)).
    Returns a random.Random positioned right AFTER those outputs."""
    assert len(words) >= 624, "need >=624 consecutive full 32-bit outputs"
    state = tuple(untemper(w) for w in words[-624:])
    rng = random.Random()
    rng.setstate((3, state + (624,), None))
    return rng


if __name__ == "__main__":
    r = random.Random()
    outs = [r.getrandbits(32) for _ in range(624)]
    clone = clone_from_outputs(outs)
    ok = all(clone.getrandbits(32) == r.getrandbits(32) for _ in range(1000))
    print("PASS" if ok else "FAIL")
