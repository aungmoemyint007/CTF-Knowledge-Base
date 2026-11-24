"""
mt19937_recover.py — recover Python's MT19937 state from FULL or TRUNCATED outputs.

Why this exists
---------------
Python's `random` (MT19937) is linear over GF(2): every output bit is a fixed XOR
of the 624-word (19937-bit) seeded state. So ANY linear view of enough output bits
recovers the whole state — you do NOT need full 32-bit outputs. This cracks:
  - random.getrandbits(k)                 (top k bits of an output)
  - random.random()                       (top 27 bits of output i, top 26 of i+1)
  - random.choices(pop, k=..)  |pop|=2^b  (top b bits of the FIRST output per draw)
  - random.randrange / randint (power-of-2 or via _randbelow — see note)
  - random.shuffle (harder: rejection sampling hides draw count — avoid as a source)

Two entry points
----------------
1) TruncatedRecover — submit per-output known-bit info, in stream order, then solve().
   Handles the truncated cases above. This is the general workhorse.
2) For 624 *consecutive full* 32-bit outputs, use mt19937_untemper.py (faster, no linalg).

Proven on BroncoCTF "Probably Unbreakable" (random.choices over a 64-char set):
each letter leaks the top 6 bits of an even output; 320 lines of 15 letters gave
28 800 equations, rank 19937, exact state recovery. See solve-log.md.

Requires: numpy.
"""
import numpy as np
import random

N = 624
M = 397
MATRIX_A = 0x9908b0df
NBITS = N * 32  # 19968 unknowns; effective rank max = 19937 (low 31 bits of word0 are free)

# --------------------------------------------------------------------------
# symbolic MT: each state bit is a basis vector (python int bitmask); XOR = GF(2) add
# --------------------------------------------------------------------------

def _init_state():
    return [[1 << (w * 32 + b) for b in range(32)] for w in range(N)]

def _twist(mt):
    """In-place symbolic twist, replicating CPython's sequential (in-place) update order."""
    for kk in range(N):
        nxt = mt[(kk + 1) % N]
        y0 = nxt[0]
        src = mt[(kk + M) % N]
        cur31 = mt[kk][31]
        neww = [0] * 32
        for j in range(32):
            if j + 1 < 31:
                yshift = nxt[j + 1]
            elif j + 1 == 31:
                yshift = cur31
            else:
                yshift = 0
            v = src[j] ^ yshift
            if (MATRIX_A >> j) & 1:
                v ^= y0
            neww[j] = v
        mt[kk] = neww

def _temper(word):
    y = list(word)
    y = [y[j] ^ (y[j + 11] if j + 11 < 32 else 0) for j in range(32)]
    C1 = 0x9d2c5680
    y = [y[j] ^ (y[j - 7] if (j - 7 >= 0 and (C1 >> j) & 1) else 0) for j in range(32)]
    C2 = 0xefc60000
    y = [y[j] ^ (y[j - 15] if (j - 15 >= 0 and (C2 >> j) & 1) else 0) for j in range(32)]
    y = [y[j] ^ (y[j + 18] if j + 18 < 32 else 0) for j in range(32)]
    return y

# --------------------------------------------------------------------------
# GF(2) solve (bit-packed numpy Gaussian elimination)
# --------------------------------------------------------------------------

def _solve(equations):
    """equations: list of (mask:int over NBITS vars, val:0/1). -> (x list, rank)."""
    neq = len(equations)
    W = (NBITS + 63) // 64
    A = np.zeros((neq, W), dtype=np.uint64)
    bvec = np.zeros(neq, dtype=np.uint8)
    for i, (mask, val) in enumerate(equations):
        bvec[i] = val & 1
        m, wi = mask, 0
        while m:
            A[i, wi] = np.uint64(m & 0xFFFFFFFFFFFFFFFF)
            m >>= 64
            wi += 1
    pivots = {}
    prow = 0
    for col in range(NBITS):
        if prow >= neq:
            break
        wi, bit = col >> 6, np.uint64(col & 63)
        shifted = (A[prow:, wi] >> bit) & np.uint64(1)
        nz = np.nonzero(shifted)[0]
        if nz.size == 0:
            continue
        r = prow + int(nz[0])
        if r != prow:
            A[[prow, r]] = A[[r, prow]]
            bvec[prow], bvec[r] = bvec[r], bvec[prow]
        allb = (A[:, wi] >> bit) & np.uint64(1)
        allb[prow] = 0
        rows = np.nonzero(allb)[0]
        if rows.size:
            A[rows] ^= A[prow]
            bvec[rows] ^= bvec[prow]
        pivots[col] = prow
        prow += 1
    x = [0] * NBITS
    for col, pr in pivots.items():
        x[col] = int(bvec[pr])
    return x, len(pivots)

def _state_words(x):
    return [sum(x[w * 32 + b] << b for b in range(32)) for w in range(N)]

# --------------------------------------------------------------------------
# public API
# --------------------------------------------------------------------------

class TruncatedRecover:
    """
    Feed the generator's outputs in stream order. For each 32-bit output either:
      - submit_bits(known)  where known = dict {bit_index: value}  (bit 31 = MSB), or
      - skip()              if that output is fully unknown (still advances the state).
    Convenience:
      - submit_top(value, k)  : top k bits known (getrandbits-style / choices index)
      - submit_full(value)    : all 32 bits known
    Then call solve() -> a random.Random reproducing the ENTIRE stream from output 0.
    Replay the challenge's exact draw sequence on it to predict later values.
    """
    def __init__(self):
        self._mt = _init_state()
        self._mti = N  # force twist on first output
        self._eqs = []

    def _next_word_sym(self):
        if self._mti >= N:
            _twist(self._mt)
            self._mti = 0
        w = self._mt[self._mti]
        self._mti += 1
        return w

    def submit_bits(self, known: dict):
        tw = _temper(self._next_word_sym())
        for bitpos, val in known.items():
            self._eqs.append((tw[bitpos], val & 1))

    def submit_top(self, value: int, k: int):
        """Top k bits of this output are known (== value, a k-bit integer, MSB-first)."""
        known = {31 - i: (value >> (k - 1 - i)) & 1 for i in range(k)}
        self.submit_bits(known)

    def submit_full(self, value: int):
        self.submit_bits({31 - i: (value >> (31 - i)) & 1 for i in range(32)})

    def skip(self):
        self._next_word_sym()

    def n_eqs(self):
        return len(self._eqs)

    def solve(self, require_full_rank=True):
        x, rank = _solve(self._eqs)
        if require_full_rank and rank < 19937:
            raise ValueError(f"rank {rank} < 19937 — feed more outputs (need ~19937 indep. bits)")
        rng = random.Random()
        rng.setstate((3, tuple(_state_words(x)) + (N,), None))
        return rng


def recover_from_choices(indices, popsize, per_random_call=2):
    """
    Helper for random.choices(pop, k=..) with |pop| a power of two (popsize=2^b).
    `indices` = flat list of chosen indices (pop.index(char)) in draw order.
    Each choices() draw = one random() = `per_random_call` MT words; we learn the
    top b bits of the FIRST word of each draw (b = log2(popsize)).
    Returns a cloned random.Random reproducing the stream from the start.
    """
    b = popsize.bit_length() - 1
    assert (1 << b) == popsize, "popsize must be a power of two"
    r = TruncatedRecover()
    for idx in indices:
        r.submit_top(idx, b)            # first word: top b bits known
        for _ in range(per_random_call - 1):
            r.skip()                    # remaining word(s) of this random() draw: unknown
    return r.solve()


if __name__ == "__main__":
    # self-test: simulate random.choices over a 64-char set and recover the next key
    import os
    ks = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    random.seed(os.urandom(32))
    B = 300
    picks = ["".join(random.choices(ks, k=15)) for _ in range(B)]
    secret_key = random.choices(ks, k=20)          # the value we want to predict
    idxs = [ks.index(c) for line in picks for c in line]
    rng = recover_from_choices(idxs, len(ks))
    for _ in range(B):
        rng.choices(ks, k=15)                       # replay to the same stream position
    pred = rng.choices(ks, k=20)
    print("PASS" if pred == secret_key else "FAIL")
