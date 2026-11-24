---
name: crypto-ctf
description: Cryptography CTF and authorized crypto security research. Use for ANY crypto challenge — weak PRNG recovery (Python random/MT19937 from full or truncated outputs, LCG, getrandbits, random.random top-bit leaks), RSA (small e, common modulus, Wiener, Håstad, Franklin-Reiter, partial-key, Fermat, close primes), AES modes (ECB cut-and-paste/byte-at-a-time, CBC bit-flip & padding oracle, CTR nonce reuse, GCM forbidden-nonce), XOR/classical (single/multi-byte XOR, crib drag, Vigenère, substitution), hashes (length extension, collisions), discrete log / ECC / lattices, and encoding puzzles. Routes to reference/ (toolbelt, rng, rsa, aes-modes, classical, ecc-dlp), playbooks/ (methodology, prng, rsa, aes, xor-classical), and scripts/ (connect.py, mt19937_recover.py, mt19937_untemper.py, lcg_recover.py, xor_tools.py). Trigger when the user says crypto, RSA, AES, XOR, PRNG/MT19937/Mersenne, LCG, padding oracle, nonce reuse, discrete log, "decrypt this", "recover the key/seed", or hands over ciphertext + a source snippet. After EVERY solve, run the §7 ritual: append to solve-log.md and fold the lesson into reference/playbooks/scripts. Authorized/CTF targets only.
---
# crypto-ctf

Cryptography, loop-driven. The goal is never "run a tool" — it is **find the one broken assumption (weak randomness, reused nonce, malleable mode, small parameter, oracle) and turn it into key/plaintext recovery**, then leave behind a clean, re-runnable `solve.py`.

> Scripts live in `scripts/` and are the fast path. `connect.py` handles the annoying socket details (block-buffered output, prompt-gluing, rate-limit retries). `mt19937_recover.py` recovers Python's RNG from **full OR truncated** outputs via GF(2) linear algebra. `mt19937_untemper.py` is the classic 624-consecutive-output clone. `lcg_recover.py` cracks LCGs. `xor_tools.py` does single/multi-byte XOR + crib drag.

---

## 0. Before anything: scope

CTF challenge, your own target, or an authorized engagement only. If a "target" is a live third-party service with no authorization, stop and ask. Everything below assumes a challenge you were given (source snippet + a `nc` endpoint or a file).

---

## 1. Mental model — read the source, find the broken assumption

Crypto CTFs almost always **hand you the source**. The bug is never "AES is broken" — it's *how* they used it. Read the source and name the single wrong assumption out loud before touching a tool:

```
"They seed nothing / use Python random  → PRNG state is recoverable → predict the key."
"They reuse the CTR nonce across messages → keystream reuse → XOR ciphertexts."
"e=3 and no padding, message small       → plaintext = integer cube root."
"Same n, two different e (gcd=1)          → common-modulus → Bézout recovers m."
"CBC and the server tells me pad valid?   → padding oracle → decrypt byte-by-byte."
"primes p,q close together                → Fermat factorization."
"They XOR the flag with a repeating key    → known-plaintext crib drag."
```

That one sentence is the whole solve. Everything after is mechanics.

### Decision tree

```
Source uses `random`/`np.random`/Mersenne/getrandbits/shuffle/choices?
    → PRNG recovery                          → playbooks/prng.md   (scripts/mt19937_recover.py)
Source uses a hand-rolled x_{n+1}=a*x+c mod m?
    → LCG recovery                           → scripts/lcg_recover.py
RSA (n, e, c given)?                          → playbooks/rsa.md    (reference/rsa.md attack tree)
AES / block cipher?
    ECB (detectable repeated blocks)         → playbooks/aes.md §ECB
    CBC + "valid padding?" oracle            → playbooks/aes.md §padding-oracle
    CBC, want to flip plaintext              → playbooks/aes.md §bit-flip
    CTR/GCM nonce reused                      → playbooks/aes.md §nonce-reuse
XOR / Vigenère / substitution / encoding?    → playbooks/xor-classical.md  (scripts/xor_tools.py)
Discrete log / ECC / "find k in g^k" / lattice? → reference/ecc-dlp.md
Don't know what you have?                     → playbooks/methodology.md  (identify first)
Need Sage/pycryptodome/z3/RsaCtfTool?         → reference/toolbelt.md
```

---

## 2. Identify (always first)

Before choosing an attack, classify what you're holding:

- **Given a `.py`/source?** Read it top-to-bottom. Note: every call to a random source, every modulus/exponent, every mode of operation, every place the server acts as an *oracle* (returns "ok/error", timing, padding validity).
- **Given only ciphertext/blob?** Check encoding first (`base64`/`hex`/`base85`), entropy (high = encrypted/compressed, structured = classical), block size (len multiple of 16 → AES/DES-block).
- **Given a `nc` endpoint?** Interact with `scripts/connect.py`. Map it as an oracle: what does it leak, what can you feed it, what does its answer tell you?

Name the class, then open the matching playbook.

---

## 3. The broken-assumption cheat-sheet (what you see → what to do)

| What the source/behavior shows | Attack | Where |
|---|---|---|
| `random.*` used for keys, no strong seed | recover MT19937 state → predict | prng.md |
| `random.choices(64-char set)` / `random.random()` truncated | GF(2) recovery from **top bits** | prng.md, mt19937_recover.py |
| 624 consecutive 32-bit outputs available | untemper → clone | mt19937_untemper.py |
| `x=(a*x+c)%m` visible outputs | solve a,c,m from outputs | lcg_recover.py |
| RSA `e=3`, `m^e < n` | integer e-th root | rsa.md |
| RSA same `m`, e recipients (e=k) | Håstad broadcast (CRT + root) | rsa.md |
| RSA same `n`, two `e` (gcd=1) | common modulus (Bézout) | rsa.md |
| RSA `d` small (`d < n^0.292`) | Wiener / Boneh-Durfee | rsa.md |
| RSA `p,q` close | Fermat factorization | rsa.md |
| RSA partial `p` / bits of `d` | Coppersmith (Sage `small_roots`) | rsa.md |
| AES-ECB, control part of plaintext | byte-at-a-time decryption | aes.md |
| AES-CBC + padding-valid oracle | padding oracle | aes.md |
| AES-CBC, want targeted plaintext | IV/prev-block bit-flip | aes.md |
| CTR/GCM nonce reused | keystream XOR / forbidden attack | aes.md |
| repeating-key XOR | Hamming-distance keysize + freq | xor_tools.py |
| hash(secret‖data), append control | length-extension (hashpumpy) | reference/classical.md |

---

## 4. Worked example — `Probably Unbreakable` (BroncoCTF, MT19937 truncated)

The canonical "Python `random` is not encryption" solve; the PRNG playbook is drawn from it.

- **Source:** server XORs the flag with `random.choices(keystring, k=len(flag))` where `keystring` is **exactly 64 chars = 2⁶**. It first prints `n` "random letter" lines (also `random.choices` from the same 64-char set). Default seeding (`os.urandom`) → seed unguessable; the `datetime.now()` "Access time" print is a **red herring**.
- **The leak:** `random.choices` on a 64-element population computes `population[floor(random()*64)]`. `floor(random()*64)` = the **top 6 bits of the first 32-bit MT output** consumed by that `random()` call (`random()` consumes 2 words; you learn 6 bits of every *even* output). So each printed letter's index leaks 6 linear equations on the MT state.
- **Why it breaks:** MT19937's twist + tempering are **linear over GF(2)**. 19937 independent output bits → recover the full seeded state by Gaussian elimination.
- **Attack:** request `a=0` scrambles, `b=320` letter-lines (320×15 letters ×6 bits = 28 800 equations ≫ 19 937 needed), `c=3` flag encryptions. Feed the leaked 6-bit indices to `scripts/mt19937_recover.py`, solve (rank hit 19937), clone `random.Random`, **replay the exact call sequence** (320 pickings, then the flag-key `choices`), XOR back.
- **Win:** `bronco{4t_l3a5t_1mpr0b4b1e_th0ugh}` — all 3 encryptions decrypted identically (built-in cross-check).

Three traps this example teaches (all in `reference/gotchas.md`):
1. **Block-buffered socket** — the challenge uses `print()` over a socket, so stdout is *fully* buffered: nothing arrives until you send the inputs (and often only flushes at program exit). Don't wait for a prompt you'll never see — send, then read to EOF. `connect.py` handles this.
2. **Prompt has no newline** — `input("...?")` emits no `\n`, so the first data line arrives *glued* to the prompt (`"...want? MgxV..."`). Strip known prompt strings before parsing.
3. **Rate-limited endpoint** — rapid reconnects get instant EOF (0 bytes); retry with a few-second backoff. `connect.py` retries.

Plus the core lesson: **`random.choices`/`random.random`/`shuffle` leak partial MT bits; you don't need full 32-bit outputs — GF(2) linear algebra recovers state from any linear view of enough output bits.**

---

## 5. Loop discipline

```
identify → name the broken assumption → build ONE stage → verify locally → next stage
```

- **Simulate the challenge locally first.** Re-create the server logic with a known flag/seed, run your solver against it, assert it recovers the known answer *before* spending remote attempts. (This caught every bug in the MT solve.)
- Verify each recovered quantity (seed, key, one plaintext block) against a check the challenge gives you (a crib, a known prefix like `flag{`, a second ciphertext) before building on it.
- Keep parameters (n, e, offsets, counts) named at the top of `solve.py`, not inline magic.
- When remote fails but local works: re-check parsing (glued prompts, encoding), byte order, and off-by-one in how many RNG draws precede the target.

---

## 6. Toolbelt (reach for these, don't reinvent)

`reference/toolbelt.md` has install + usage. Fast list:
- **pycryptodome** (`Crypto.*`) — AES/RSA/number theory primitives.
- **SageMath** — the crypto multitool: `small_roots` (Coppersmith), discrete log, lattices (LLL), polynomial rings, EC groups. Use for anything algebraic.
- **sympy / gmpy2** — factoring helpers, `iroot`, modular inverse, CRT.
- **z3-solver** — constraint/bit puzzles, some PRNG and stream reconstructions.
- **RsaCtfTool** — throws every classic RSA attack at `(n,e,c)`; try it before hand-rolling.
- **factordb** (API/`factordb-pycli`) — is `n` already factored? Check first.
- **hashpumpy** — Merkle–Damgård length extension.

---

## 7. Bank the lesson (MANDATORY — do this the moment the flag drops)

Solving is only half the value; the other half is **growing this skill**. The instant a challenge is solved, before moving on:

1. **Append an entry to `solve-log.md`** using the template there — class/params, the broken assumption, the chain, *what was new or cost time*, the reusable takeaway, and the solve path.
2. **Fold each generalizable lesson into the right file**:
   - a silent time-sink or footgun → `reference/gotchas.md`
   - a per-class technique or cleaner recipe → the matching `playbooks/*.md` or `reference/*.md`
   - a reusable code snippet → a `scripts/*` helper (with a comment on *why*)
3. **If a script had a bug or sharp edge**, fix the script — don't just note it.

Rule of thumb: if you say "ah, *that's* the trick" or "that wasted 20 minutes", it belongs in a file. A solve that teaches nothing new still gets a one-line log entry. Never skip this step — a lesson not written is a lesson re-paid.

### Detailed writeup (MANDATORY)

Alongside `solve.py` and the `solve-log.md` entry, save a detailed `writeup.md` for every solved challenge. Write it like a teammate handoff: it should explain the broken assumption, the recovery path, and the exact checks that proved the solve was correct.

Minimum writeup shape:

1. `Summary` — challenge type, broken assumption, and final recovery result.
2. `Given data` — ciphertexts, source facts, oracle behavior, or parameters that mattered.
3. `Why it breaks` — the shortest precise explanation of the flawed construction.
4. `Attack plan` — the recovery chain in plain language.
5. `Math / exploit details` — equations, replay order, key derivation, or oracle logic needed to reproduce the solve.
6. `Final solver` — point at the canonical `solve.py` and expected output.
7. `Lessons learned` — reusable recognition signals and footguns.

Prefer concrete reasoning over textbook crypto background. The goal is replayability and pattern recognition, not a lecture.

---

## Layout

```
crypto-ctf/
├── SKILL.md                     ← you are here
├── solve-log.md                 lessons banked from every solve (UPDATE AFTER EACH WIN — §7)
├── reference/
│   ├── toolbelt.md              sage/pycryptodome/z3/RsaCtfTool/factordb — install + usage
│   ├── rng.md                   MT19937 internals, random.random/choices/shuffle bit-leak math, LCG
│   ├── rsa.md                   the RSA attack decision tree (every classic attack + trigger)
│   ├── aes-modes.md             ECB/CBC/CTR/GCM attacks, when each applies
│   ├── classical.md            XOR, Vigenère, substitution, encodings, hash length-extension
│   ├── ecc-dlp.md               discrete log (Pohlig-Hellman, BSGS), ECC, lattice/LLL basics
│   └── gotchas.md               the silent killers (buffered sockets, off-by-one draws, endianness)
├── playbooks/
│   ├── methodology.md           identify → classify → attack, in depth
│   ├── prng.md                  full PRNG recovery: MT19937 (full & truncated), LCG, replay math
│   ├── rsa.md                   worked RSA attacks step-by-step
│   ├── aes.md                   ECB byte-at-a-time, padding oracle, bit-flip, nonce reuse
│   └── xor-classical.md         crib drag, keysize detection, frequency analysis
└── scripts/
    ├── connect.py               robust nc client (buffered output, prompt-strip, retry) + local-sim helper
    ├── mt19937_recover.py       GF(2) state recovery from FULL or TRUNCATED outputs → cloned Random
    ├── mt19937_untemper.py      classic 624-consecutive-output untemper clone
    ├── lcg_recover.py           recover a,c,m and predict an LCG from outputs
    └── xor_tools.py             single/repeating-key XOR, crib drag, keysize by Hamming distance
```

Authorized targets only. Read the source, name the broken assumption, recover the key, leave a clean script — then bank the lesson.
