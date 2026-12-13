# reference/rng.md — weak PRNG internals & the bit-leak math

The single most common "easy crypto" trap: using a **non-cryptographic PRNG** (Python
`random`, `numpy.random`, a hand-rolled LCG) for keys/nonces/OTP. All are predictable.

---

## Python `random` == MT19937

- 624 × 32-bit words of state (19937 effective bits). Seeded from `os.urandom` by default
  (so **seed guessing is hopeless** — go after the *state* via outputs).
- **Linear over GF(2):** the twist and the tempering are only shifts, XORs, and AND-with-
  constant. Therefore **every output bit is a fixed XOR of state bits.** Any linear view of
  ≥19937 independent output bits recovers the entire state.

### What each API leaks (per underlying 32-bit output word)

| API call | words consumed | what you learn |
|---|---|---|
| `getrandbits(32)` | 1 | the **full** word (tempered) |
| `getrandbits(k)`, k<32 | 1 | the **top k bits** (`word >> (32-k)`) |
| `random()` | 2 | top 27 bits of word A, top 26 of word B (`(A>>5)*2^26 + (B>>6)` / 2^53) |
| `randbelow(n)` / `randrange(n)` | ≥1 | `getrandbits(n.bit_length())`, **rejection-sampled** (draw count varies if n not 2^k) |
| `choices(pop, k=1)`, \|pop\|=n | 1 per pick | `floor(random()*n)`… wait — see below |
| `shuffle(list)` | many | Fisher–Yates `_randbelow`; rejection hides counts → **bad source, avoid** |

### The `random.choices` leak (the Probably-Unbreakable case)

`random.choices(pop, k=1)` with equal weights does `pop[floor(random()*n)]`. Since `random()`
returns `((A>>5)<<26 | (B>>6)) / 2^53` where A,B are two MT outputs:

```
floor(random() * n)   for n = 2^b   ==   A >> (32 - b)   ==   top b bits of the FIRST word A
```

So for a **power-of-two population** each pick leaks the top `b = log2(n)` bits of one word,
and the second word (B) is unused/unknown. For a 64-char set → **top 6 bits of every even
output**. (Non-power-of-two n: `floor(random()*n)` mixes A and B non-linearly in the low bits —
still usable but messier; prefer the power-of-two case, which CTF authors love.)

Verify any such claim locally in 3 lines before trusting it:
```python
r=random.Random(1234); [r.getrandbits(32)>>26 for _ in range(2)]     # top6 of words
r=random.Random(1234); [int(r.random()*64) for _ in range(1)]        # == first of the above
```

### Recovering the state

- **624 consecutive FULL outputs** (`getrandbits(32)`×624): invert the tempering directly →
  `scripts/mt19937_untemper.py`. Instant, no linear algebra.
- **Truncated / partial outputs** (getrandbits(k<32), random(), choices): build GF(2)
  equations from known bits and solve → `scripts/mt19937_recover.py` (`TruncatedRecover`,
  `recover_from_choices`). Need ~19937 independent known bits; feed extra for margin.
- After solving you get a `random.Random` clone reproducing the stream **from output 0**.
  Then **replay the challenge's exact draw sequence** (same calls, same k) to advance to the
  target, and generate the predicted value. Off-by-one in draw count = wrong prediction, so
  mirror the server's calls literally (`for _ in range(b): rng.choices(ks,k=15)`).

### CPython twist — the in-place gotcha

The twist updates `mt[]` **in place, sequentially**; later indices read already-updated words
(`mt[kk+397-624]` for kk≥227, and `mt[623]` uses the freshly-written `mt[0]`). A symbolic model
must replicate that order exactly — a snapshot/copy gives subtly wrong equations. (Handled
correctly in `mt19937_recover.py::_twist`.)

Tempering (for reference):
```
y ^= y >> 11
y ^= (y << 7)  & 0x9D2C5680
y ^= (y << 15) & 0xEFC60000
y ^= y >> 18
```

---

## numpy `RandomState` (legacy) — also MT19937

`numpy.random.RandomState` uses MT19937 too, but draws differently (e.g. `random_sample`
uses `(a>>5)*67108864+(b>>6)` like CPython; `randint` uses Lemire/masked rejection). Same
recovery idea; adapt the bit extraction. `numpy.random.default_rng()` is **PCG64**, not MT —
different attack (PCG is invertible with enough output but not via this tool).

---

## LCG:  x_{n+1} = (a·x_n + c) mod m

- If consecutive **full** outputs are visible: recover m from `gcd` of
  `t_n = s_{n+1}s_{n-1} − s_n²` (multiples of m), then a, then c → `scripts/lcg_recover.py`.
- If outputs are **truncated** (only high bits printed): it's a **truncated LCG** →
  lattice/LLL problem (see `ecc-dlp.md`). Sage or a small LLL usually nails it.
- Java `util.Random` = a 48-bit LCG (`a=0x5DEECE66D, c=0xB`); `nextInt` gives top bits of the
  48-bit state → brute the low 16 bits or lattice. glibc `rand()` = additive feedback, not a
  pure LCG — different.

---

## Quick identification

```
uses python `random`/`np.random`, no seed or seed from time/pid?  → MT recovery
prints many values from a small fixed alphabet?                    → choices/getrandbits bit-leak
`x = (a*x + c) % m` in source?                                      → LCG recover
seed = int(time.time()) / small range?                             → brute the seed directly
Java/`nextInt`, glibc `rand()`?                                    → language-specific, see above
```
