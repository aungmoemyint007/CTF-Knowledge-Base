"""
lcg_recover.py — recover a Linear Congruential Generator and predict it.

LCG:  x_{n+1} = (a * x_n + c) mod m
Given a list of consecutive outputs, recover m, then a, then c — even when all three
are unknown. Classic in CTFs that "roll their own" RNG.

Method (unknown m):
  Let s_n = x_{n+1}-x_n. Then t_n = s_{n+1}*s_{n-1} - s_n^2 is a multiple of m for all n.
  m = gcd of several t_n (strip small spurious factors by taking gcd of many).
Given m: a = (x2-x1) * inv(x1-x0) mod m ; c = (x1 - a*x0) mod m.

If outputs are TRUNCATED (high bits only, common: they print x>>shift), this simple
version won't work — you need lattice/LLL (see reference/ecc-dlp.md, "truncated LCG").
"""
from math import gcd
from functools import reduce


def _modinv(a, m):
    return pow(a, -1, m)


def recover_lcg(outputs):
    """outputs: >=6 consecutive full LCG outputs. Returns (a, c, m)."""
    xs = list(outputs)
    assert len(xs) >= 6, "need >=6 consecutive outputs (more = more robust m)"
    s = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    t = [s[i + 1] * s[i - 1] - s[i] * s[i] for i in range(1, len(s) - 1)]
    m = abs(reduce(gcd, t))
    # verify a,c are consistent; if a small spurious factor remains, this still
    # reproduces the sequence because arithmetic is mod the true m | our m.
    a = (xs[2] - xs[1]) * _modinv((xs[1] - xs[0]) % m, m) % m
    c = (xs[1] - a * xs[0]) % m
    return a, c, m


def predict_next(outputs, a, c, m, count=1):
    x = outputs[-1] % m
    res = []
    for _ in range(count):
        x = (a * x + c) % m
        res.append(x)
    return res


if __name__ == "__main__":
    import random as _r
    m = (1 << 48) - 59
    a = _r.randrange(2, m)
    c = _r.randrange(2, m)
    x = _r.randrange(2, m)
    outs = []
    for _ in range(12):
        x = (a * x + c) % m
        outs.append(x)
    ra, rc, rm = recover_lcg(outs[:8])
    ok = (ra, rc, rm) == (a, c, m) and predict_next(outs[:8], ra, rc, rm, 4) == outs[8:12]
    print("PASS" if ok else f"FAIL got={(ra,rc,rm)} want={(a,c,m)}")
