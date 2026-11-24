# Crypto in rev — recognize it, then invert or replay it

Most "COMPUTED flag" challenges wrap a **named, weak, invertible** algorithm. The slow path is reversing the asm math by hand. The fast path is **recognizing the constant**, naming the algorithm, and re-implementing it in ~20 lines of Python — then either inverting it or replaying it forward with the recovered key.

---

## Constant → algorithm (grep the bytes / read the immediates)

| Constant (hex) | Algorithm | Notes |
|---|---|---|
| `0x01000193` / `0x100000001B3` | **FNV-1a** prime (32 / 64-bit) | `h = (h ^ byte) * prime` |
| `0x811C9DC5` / `0xCBF29CE484222325` | **FNV-1a** offset basis (init) | pairs with the prime above |
| `0x9E3779B9` | golden ratio (2^32/φ) | **xorshift**, TEA/XXTEA key schedule, splitmix, hashmix |
| `0x9E3779B97F4A7C15` | golden ratio 64 | **splitmix64** increment |
| `0xBF58476D1CE4E5B9`, `0x94D049BB133111EB` | **splitmix64** finalizer multipliers | strong tell |
| `0x2545F4914F6CDD1D` | **xorshift64\*** multiplier | |
| `0x2C1B3C6D`, `0x297A2D39` / shift-xor-mul triples | **Murmur/xxHash** style finalizer | `x ^= x>>k; x *= C; x ^= x>>k` |
| `0xEDB88320` | **CRC-32** (reflected poly) | table-driven; invertible |
| `0x04C11DB7` | CRC-32 (normal poly) | |
| `0x5851F42D4C957F2D` | **PCG** LCG multiplier | |
| `0x38D` (=987), `0x269EC3` … | small LCG constants | `next = a*x + c` |
| RC4: 256-byte KSA swap loop | **RC4** | key-schedule + PRGA XOR |
| `0x61707865` "expa" | **ChaCha/Salsa** constant | "expand 32-byte k" |

**Shift-xor-multiply chains** (`shr`+`eor`+`imul`/`mul`, repeated) are a hash **finalizer** (SplitMix/Murmur/xxHash). cat-sim used exactly this to derive its keystream seed; dog-sim used it per-action to roll `w23`.

**Rotate + xor + add** (`ror`/`rol` + `eor` + `add`) mixing a running word each step is a **stream/rolling hash** — often an order-lock (the final value only matches for the exact input sequence).

---

## Two shapes you'll meet constantly

### 1. Keystream / block cipher over a const blob (STORED-but-encrypted)
The flag bytes sit in `.rodata`/`__const`, XORed or block-encrypted with a key derived from program state. **Replay it forward** in Python once you know the key:
```python
# recover the seed/key from the logic (a register value, a score, a fixed constant),
# then re-run the exact mixer the asm used:
def splitmix_byte(state):
    state = (state + 0x9E3779B9) & 0xFFFFFFFF
    z = state
    z = ((z ^ (z >> 16)) * 0x7FEB352D) & 0xFFFFFFFF
    z = ((z ^ (z >> 15)) * 0x846CA68B) & 0xFFFFFFFF
    z ^= z >> 16
    return z & 0xFF, state
# XOR the blob byte-by-byte with the keystream → flag
```
Transcribe the asm's exact constants and operation order — off-by-one on a shift gives gibberish. Verify against known plaintext (the flag prefix `bronco{`).

### 2. Hash-gated input (CHECKED)
```c
if (fnv1a(normalize(input)) == 0x9f58d866) { /* accept */ }
```
You need a preimage. Options, cheapest first:
- **Guess** (themed word/phrase, dictionary) — try first, it's often intended.
- **Invert** if the length is short and the hash is a bijection per length.
- **Meet-in-the-middle** for fixed-length lowercase preimages → `scripts/hash_invert.c`.

---

## Inverting FNV-1a (and friends)

FNV-1a step: `h = (h ^ c) * P mod 2^32`. It's **invertible per byte** given the byte:
```python
Pinv = pow(0x01000193, -1, 2**32)      # modular inverse of the prime
# peel one byte: (h_prev ^ c) = h * Pinv  →  h_prev = (h * Pinv) ^ c
```
Because each position has 26 letter choices, a full inversion is `26^n` — but **meet-in-the-middle** halves the exponent:

- Forward: from the init state, hash all `26^(n/2)` first-halves → set a bit for each resulting mid-state.
- Backward: from the target, peel all `26^(n/2)` second-halves → each yields a required mid-state; check the bit.

A `2^32`-bit bitset is **512 MB** — fits in RAM. `26^6 ≈ 3×10^8` per side runs in seconds in C. `scripts/hash_invert.c` does exactly this for a 12-letter lowercase preimage (dog-sim's `0x9f58d866`).

### The collision insight (saved the dog-sim solve)
At 12 letters, `26^12 ≫ 2^32`, so a 32-bit hash has **billions of preimages**. The check only cares about the hash (and maybe length) — **the actual word is irrelevant**. Any preimage of the right length works. Don't hunt for "the intended word"; take the first collision the MITM spits out.

---

## CRC-32 is also invertible
CRC is linear over GF(2). To force `crc32(x) == target`, append 4 patch bytes computed by running the CRC state machine backward, or use `crcmanip`/a few lines of matrix algebra. If a challenge gates on CRC, you can *construct* input to any target CRC.

---

## LCG / xorshift PRNG (predict the stream)
If the flag is XORed with a PRNG stream seeded from something known (time, a constant, your input length), **reproduce the PRNG in Python** and regenerate the stream. Recover the seed from the first few known-plaintext bytes if needed (LCGs leak the seed from 2–3 outputs; solve the modular equations).

---

## Workflow

```
see math on the flag path  → identify the constant → name the algorithm
 STORED-encrypted          → transcribe mixer, recover key from state, replay forward in Python
 CHECKED by a hash         → guess → invert → MITM (hash_invert.c); take any valid preimage
 PRNG-XOR                   → reproduce PRNG, regenerate stream (recover seed from known plaintext)
verify against 'bronco{' / known prefix before trusting the output
```
