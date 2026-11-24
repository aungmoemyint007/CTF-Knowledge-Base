# playbook — PRNG recovery (predict the "random" key)

The pattern: the challenge uses a non-crypto PRNG for something secret (keystream, key,
nonce, token). You see *some* outputs; you recover the generator's state and predict the
secret. See `reference/rng.md` for the bit-leak math.

---

## Step 0 — confirm it's a weak PRNG and find your "view"

Read the source. Identify:
- **The generator:** Python `random` (MT19937), numpy, a hand-rolled LCG, `time`-seeded?
- **Your observation window:** what outputs does it print, and in what units (full 32-bit,
  top-k bits, floats, small-alphabet chars)?
- **The target:** what secret is drawn from the *same stream*, and **how many draws before it**?

If seeded from `time.time()` or a tiny range → skip state recovery, **brute the seed** and
match a known output. Otherwise recover state.

---

## Step 1 — ALWAYS local-sim first

Re-create the server's exact call sequence locally with a known flag/seed, run your solver,
assert it recovers the known secret. This catches every off-by-one and bit-order bug for free.

```python
import random, os
random.seed(os.urandom(32))
# ...reproduce the server's prints and secret draw exactly...
# ...run recovery, assert predicted == secret...
```

---

## Step 2 — pick the recovery method

### A) 624 consecutive full 32-bit outputs
```python
from mt19937_untemper import clone_from_outputs
clone = clone_from_outputs(outputs_624plus)   # positioned right after them
```

### B) truncated outputs (getrandbits(k<32), random(), choices over 2^k)
```python
from mt19937_recover import TruncatedRecover, recover_from_choices

# choices over a power-of-two alphabet (e.g. 64 chars):
idxs = [alphabet.index(c) for line in printed_lines for c in line]
rng  = recover_from_choices(idxs, len(alphabet))     # |alphabet| must be 2^k

# or general, hand-fed in stream order:
r = TruncatedRecover()
for out in stream:
    if out.fully_known:  r.submit_full(value)
    elif out.top_k:      r.submit_top(value, k)
    elif out.some_bits:  r.submit_bits({bitpos: bit, ...})   # bit 31 = MSB
    else:                r.skip()                            # unknown word, still advances
rng = r.solve()          # raises if rank < 19937 → feed more outputs
```

**Feed extra outputs for margin.** You need 19937 *independent* bits; dependencies mean you
often need 1.2–1.5× the naive count. For the 6-bit `choices` case, ~320 lines of 15 letters
(28 800 bits) gave rank exactly 19937 with room to spare.

### C) LCG
```python
from lcg_recover import recover_lcg, predict_next
a, c, m = recover_lcg(consecutive_full_outputs)      # >=6, more = safer
future  = predict_next(consecutive_full_outputs, a, c, m, count=k)
```
Truncated LCG (only high bits shown) → lattice/LLL, see `reference/ecc-dlp.md`.

---

## Step 3 — replay to the target, then predict

The clone reproduces the stream **from output 0**. Advance it through the *exact* same draws
the server made between the outputs you observed and the secret, then draw the secret the
same way:

```python
for _ in range(num_printed_lines):
    rng.choices(alphabet, k=line_len)     # mirror server's pickings EXACTLY
key = rng.choices(alphabet, k=flag_len)   # now generate the secret the same call it used
flag = bytes(e ^ ord(k) for e, k in zip(enc, key))
```

Mirror the server call-for-call (same function, same k). A single extra/missing `random()`
desyncs everything downstream.

---

## Step 4 — cross-check

If the challenge gives multiple encryptions/tokens, decrypt all of them — they must agree
(same flag / consistent structure). Disagreement = desync or wrong bit extraction; recheck
Step 1's local sim.

---

## Gotchas (see reference/gotchas.md)

- Symbolic MT twist must be **in-place sequential** (CPython order), not a copy.
- `floor(random()*2^b)` = top b bits of the **first** word only; the second word is unknown.
- Socket output is often **block-buffered** — send inputs before expecting any bytes.
- `input()` prompts have **no trailing newline** — the first data line arrives glued to them.
- Budget/`nc` **rate limits**: retry with backoff; batch your single request to get all data at once.
- `random.shuffle` is a **poor source** (rejection sampling hides draw counts) — use `choices`/
  `getrandbits`/`random` lines instead when the challenge lets you pick.
