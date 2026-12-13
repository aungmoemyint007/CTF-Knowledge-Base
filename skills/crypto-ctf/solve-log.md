# Solve log — lessons banked from every crypto challenge we finish

**Ritual:** the moment a challenge is solved (flag in hand), before moving on, add an entry here.
This is how the skill grows — `gotchas.md`, `reference/*`, and the playbooks are all harvested
from these entries. If a lesson is general, also fold it into the right reference/playbook file.

Template (copy this block, newest on top):

```
## <name> — <ctf/source>, <date>
- **Class:** prng | rsa | aes | xor | dlp | classical | ... (key params)
- **Broken assumption:** the single wrong thing they did (one line)
- **Chain:** what you observed → attack → recovery (terse)
- **What was new / cost time:** the non-obvious thing, the wrong turn, the fix
- **Reusable takeaway:** the sentence future-me needs → folded into <file> as <what>
- **Artifacts:** path to solve.py
```

---

## Probably Unbreakable — BroncoCTF, 2026-07-12
- **Class:** prng — Python MT19937, truncated outputs; XOR OTP with `random.choices` keystream. Flag = `bronco{4t_l3a5t_1mpr0b4b1e_th0ugh}`.
- **Broken assumption:** used `random` (MT19937) as a keystream. `keystring` was **exactly 64 chars = 2⁶**, so every printed "random letter" leaks the **top 6 bits of an MT output**. The flag XOR key comes from the *same* stream → recover state, predict key.
- **Chain:** request `a=0` scrambles / `b=320` letter-lines / `c=3` flag encryptions → parse 320×15 leaked letter indices → 6 GF(2) equations each (28 800 total ≫ 19 937) → numpy GF(2) Gaussian elimination recovers the seeded state (rank 19937) → `setstate` → **replay** the 320 `choices(k=15)` draws to reach the same stream position → regenerate the flag key `choices(k=len)` → XOR back. All 3 encryptions decrypted identically (built-in cross-check).
- **What was new / cost time:**
  1. **`floor(random()*64)` = `first_output >> 26`** — i.e. the top 6 bits of the FIRST of the two 32-bit words that `random()` consumes. Verified locally before trusting it. (Odd words fully unknown; we know all *even* outputs' top 6 bits.)
  2. **MT twist is in-place & order-dependent** — CPython's second/third twist loops read *already-updated* words (`mt[kk-227]`, and `mt[623]` uses the just-updated `mt[0]`). The symbolic twist MUST replicate sequential in-place update, not a snapshot copy, or the equations are subtly wrong.
  3. **Block-buffered socket** — bare `print()` over a socket buffers everything; nothing arrives until inputs are sent (flushes at exit). Wasted a while getting empty reads before sending. Fix: send first, read to EOF.
  4. **Prompt without newline** — `input("...want?")` glued the first data line onto the prompt → parser dropped one line (319/320). Fix: strip known prompt strings before splitting.
  5. **Rate limiting** — rapid reconnects returned instant EOF (0 bytes); needed retry+backoff. Raw-TCP egress itself was fine (confirmed via an SSH banner) — the *challenge* was throttling.
  6. **Solve cost** ~110 s for 28 800 eqs in numpy; rank came out exactly 19937 (max possible — low 31 bits of state word 0 are free and never appear).
- **Reusable takeaway:** *`random.choices` over a 2^k set, `random.random`, and `getrandbits(k<32)` all leak a LINEAR view of MT bits — you never need full 32-bit outputs; GF(2) linear algebra recovers the whole state from ~19937 independent output bits, then `setstate`+replay predicts anything. Always local-sim the recovery against a known seed first.* → folded into `reference/rng.md`, `playbooks/prng.md`, `reference/gotchas.md`, and `scripts/mt19937_recover.py` (generalized submit API) + `scripts/connect.py` (buffered/prompt/retry handling).
- **Artifacts:** `/home/gh0st69/pwn_remote.py`, `/home/gh0st69/mt_solver.py`, `/home/gh0st69/test_local.py`

## MSS_ADVANCE Revenge - picoCTF 2026, 2026-07-21
- **Class:** lattice / modular linear equations - 30 unknown 256-bit polynomial coefficients, 20 equations modulo a 1024-bit prime. Flag = `picoCTF{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}`.
- **Broken assumption:** although the polynomial is underdetermined over `GF(p)`, every coefficient is SHA-256-sized and therefore tiny compared with `p`; the small representative is recoverable with LLL.
- **Chain:** parse `p`, `(x, y)` pairs, and AES-CBC ciphertext -> build Kannan embedding with coefficient identity block, equation columns, `p` diagonal, target row `-y`, and `W = 2^256` -> LLL -> row with last coordinate `+-W` leaks `c0` -> use `c0` as AES key and unpad plaintext.
- **What was new / cost time:** SymPy's exact LLL was too slow here; `fpylll` solved the intended 51x51 basis in about 27 seconds. The recovered row may still have nonzero equation columns, so validating by decrypting with `c0` is a better quick check than requiring the whole SHA coefficient chain to match.
- **Reusable takeaway:** for underdetermined modular linear systems where unknowns are much smaller than the modulus, use Kannan embedding/CVP with a weight near the coefficient bound; validate the recovered leading secret directly when downstream crypto provides a strong check.
- **Artifacts:** `C:\Users\gh0st69\Documents\Codex\2026-07-21\hi-2\outputs\solve_mss_advance_revenge.py`

## Secure Dot Product - picoCTF 2026, 2026-07-21
- **Class:** hash length extension / linear algebra / AES key recovery. Flag = `picoCTF{n0t_so_s3cure_.x_w1th_sh@512_190c9998}`.
- **Broken assumption:** the server trusted `SHA512(secret_salt || vector_inner)` as an unforgeable authenticator, but plain Merkle-Damgard hashes are length-extension vulnerable when the secret prefix length is known.
- **Chain:** parse trusted vectors and salted hashes -> query original trusted dot products -> length-extend one trusted vector hash with appended comma-separated coefficients -> submit a wire-escaped string that decodes to SHA glue padding but sanitizes/parses into a longer integer vector -> recover suffix AES-key bytes with unit-vector extensions -> solve the remaining prefix bytes from the five original dot-product equations -> decrypt AES-CBC flag.
- **What was new / cost time:** the first local solver hung because it consumed the first prompt while parsing the banner, then waited for it again. Also, not every random instance is solvable: if the shortest trusted vector prefix is too long or the original equations lack rank, reconnect and retry.
- **Reusable takeaway:** when a service authenticates structured input with `hash(secret || message)`, length extension can append attacker-controlled structure under the same MAC. For dot-product oracles, append unit vectors to turn each forged authenticated message into one key-coordinate equation, then use original equations for any prefix you could not append past.
- **Artifacts:** `C:\Users\gh0st69\Documents\Codex\2026-07-21\hi-2\outputs\solve_secure_dot_product.py`

## 2026-07-23 - The Last Dance

- class/params: ChaCha20 stream cipher, 32-byte key, 12-byte nonce, known plaintext plus encrypted flag.
- broken assumption: Reusing the same ChaCha20 key and nonce for two messages reuses the keystream.
- chain: XOR known plaintext with its ciphertext to recover the keystream prefix, then XOR that keystream with the encrypted flag.
- result: `HTB{und3r57AnD1n9_57R3aM_C1PH3R5_15_51mPl3_a5_7Ha7}`.
- takeaway: Stream cipher nonce reuse collapses security to many-time pad; any known plaintext recovers matching keystream bytes for all ciphertexts under that key/nonce.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_the_last_dance\solve.py`.

## 2026-07-23 - Baby Time Capsule

- class/params: RSA, 1024-bit moduli, fixed plaintext flag, `e = 5`, no padding, fresh modulus per request.
- broken assumption: Encrypting the same message with small public exponent under enough coprime moduli without padding enables H�stad broadcast recovery.
- chain: request five capsules, CRT-combine the five ciphertext congruences to reconstruct `m^5`, then take the exact integer fifth root.
- result: `HTB{ad7328b1cc95e713eecc1773bd9d740b}`.
- takeaway: RSA must use randomized padding; changing only `n` does not protect repeated plaintext when `e` is small and the attacker can collect `e` encryptions.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\baby_time_capsule\solve.py`.

## 2026-07-23 - Baby Frame

- class/params: CCSDS packet construction; Space Packet APID 42 carrying `HEALTHCHECK`, TC Transfer Frame SCID 12 and VCID 3.
- broken assumption / task shape: no cryptographic break; the service accepts one correctly formatted CCSDS frame.
- chain: build a 6-byte Space Packet primary header with packet type 1, unsegmented sequence flags, and data length `len(payload)-1`; wrap it in a 5-byte TC frame primary header with frame length `5 + len(space_packet) - 1`; send the frame bytes directly.
- result: `HTB{468d4a024710684654d7d2e1b35c55f9}`.
- takeaway: CCSDS length fields are often counts minus one. For this challenge, no TC segment header or FECF was needed.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\baby_frame\solve.py`.

## 2026-07-23 - Baby Encryption

- class/params: affine byte substitution over modulus 256, `c = (123*m + 18) mod 256`.
- broken assumption: A linear congruential transform with invertible multiplier is not encryption; it is directly reversible byte-by-byte.
- chain: compute `123^-1 mod 256`, then decrypt each byte as `m = 123^-1 * (c - 18) mod 256`.
- result: `HTB{l00k_47_y0u_r3v3rs1ng_3qu4710n5_c0ngr475}`.
- takeaway: For affine byte ciphers, check `gcd(a, 256) == 1`; if so, modular inversion instantly recovers plaintext.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\baby_encryption\solve.py`.

## 2026-07-23 - Rhome

- class/params: Diffie-Hellman over prime `p = 2*q*r + 1`, with 42-bit prime `q`, 512-bit prime `r`, and `g = h^(2r) mod p`.
- broken assumption: The generator is forced into the order-`q` subgroup, so the DH secret only has about 42 bits of discrete-log hardness.
- chain: fetch `p,g,A,B`, factor `(p-1)/2` to recover small `q`, solve `A = g^a mod p` with baby-step/giant-step in the small subgroup, derive `B^a`, then decrypt AES-ECB with `sha256(ss)[:16]`.
- result: `HTB{d8c3e1f8cbc5a7ec2608d953b9f07909}`.
- takeaway: DH parameters must use a generator of a large-prime-order subgroup and validate subgroup membership; tiny subgroup order reduces DH to a feasible discrete log.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_rhome\solve.py`.

## 2026-07-23 - Embryonic Plant

- class/params: LCG over hidden 768-bit prime modulus `r`, with multiplier/addend equal to RSA factors `p,q`; public `n = p*q*r`; AES key is `sha256(d)` where `d = e^-1 mod phi(n)`.
- broken assumption: Five consecutive LCG states leak multiples of the hidden modulus via determinant relations, and `r` is also a factor of public `n`.
- chain: compute differences of consecutive states, take gcd of `d[i+2]*d[i] - d[i+1]^2`, recover `r = gcd(n, determinant_gcd)`, recover `p` and `q` from two LCG equations modulo `r`, compute `d`, and decrypt AES-ECB.
- result: `HTB{fa0168618a21cc4b0aca1692b1dfa00c}`.
- takeaway: Hidden-modulus LCGs are recoverable from enough outputs; when the modulus is also embedded in a public composite, `gcd(n, leaked_multiple)` strips away determinant cofactors cleanly.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_embryonic_plant\solve.py`.

## 2026-07-23 - Quantum-Safe

- class/params: 3-dimensional integer linear transform over `ZZ`; plaintext character is the first coordinate, two random coordinates are bounded in `[0, 100]`, and a fixed offset `r` has coordinates in `[0, 10]`.
- broken assumption: A public invertible matrix plus a tiny secret translation is not encryption; the small offset can be brute-forced and the inverse matrix reveals the plaintext coordinate.
- chain: parse output triples, compute the rational inverse of the public matrix, brute-force all `11^3` candidate offsets, and keep the unique candidate where every decoded vector is integral with printable first coordinate and valid bounded noise coordinates.
- result: `HTB{r3duc1nG_tH3_l4tTicE_l1kE_n0b0dY's_pr0bl3M}`.
- takeaway: For affine/vector encodings over integers, check invertibility first, then use any small secret offset or bounded noise range as a validation oracle after inversion.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_quantum_safe\solve.py`.

## 2026-07-23 - Protein Cookies

- class/params: Flask/Python2 cookie auth, payload is base64 query string `username=...&isLoggedIn=...`, signature is base64 of `sha512(secret || payload).hexdigest()`, with 16-byte random secret.
- broken assumption: Plain SHA-512 prefix-MAC is length-extension vulnerable; appending a duplicate `isLoggedIn=True` works because `parse_qs(...)[-1]` trusts the last value.
- chain: request `/` to obtain guest `login_info`, decode payload and digest, compute SHA-512 glue padding for `secret || payload`, continue SHA-512 over `&isLoggedIn=True`, base64 the forged payload/signature, replace the session cookie, and fetch `/program` to download the real PDF.
- result: `HTB{l1ght_w31ght_b4b3h!}`.
- what cost time: `requests.Session` can accidentally send the original guest cookie alongside a per-request replacement; clearing/replacing the session cookie avoided duplicate cookie names and made Flask read the forged value.
- takeaway: For `hash(secret || structured_query)` MACs, length extension plus duplicate-parameter precedence is often enough for auth bypass; when exploiting cookies, inspect whether your client sends duplicate cookie names.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_protein_cookies\solve.py`.

## 2026-07-23 - RSAisEasy

- class/params: RSA with `e = 65537`, `n1 = p*q`, `n2 = q*z`, two encrypted flag halves, and leaked `(n1 * E) + n2` where `E` is random bytes interpreted as an integer.
- broken assumption: Hiding `n2` by adding a multiple of `n1` does not hide the shared prime; `gcd(n1, n1*E + n2) = gcd(n1, n2) = q`.
- chain: parse `n1,c1,c2,leak`, recover `q = gcd(n1, leak)`, compute `p = n1/q`, recover `n2 = leak mod n1`, compute `z = n2/q`, derive both private exponents, decrypt the two ciphertext halves, and concatenate.
- result: `HTB{1_m1ght_h4v3_m3ss3d_uP_jU$t_4_l1ttle_b1t?}`.
- takeaway: For RSA outputs involving `n1*k + n2`, always reduce modulo `n1` and run `gcd` checks; shared primes survive additive masking by multiples of a known modulus.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\RSAisEasy\solve.py`.

## 2026-07-23 - Noncesense Encryption

- class/params: custom stream cipher; secret generator is `bytes_to_long(FLAG)`, base key for counter `i` is `FLAG_INT mod ((nonce+i)*0x13373)`, and `nonce = int(time())` at service start.
- broken assumption: Chosen plaintext reveals the keystream, and the 50-bit XOR state mixer is invertible, so each encryption leaks one modular residue of the flag integer under a time-derived modulus.
- chain: send blank messages so ciphertext equals keystream, invert the first 50-bit output block by reversing 25 rounds of `(kh, kl) = (kl, kh ^ kl)`, collect residues for consecutive counters, brute-force nonce in a small wall-clock window, use generalized CRT on moduli `0x13373*(nonce+i)`, and decode the CRT solution as the flag bytes.
- result: `HTB{ba74247b554665779c46da784fdc19e6}`.
- takeaway: Homebrew stream ciphers that derive keystream from `secret mod predictable_modulus` can become a residue oracle; if the modulus changes predictably, enough chosen-plaintext samples plus CRT recover the secret integer.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_noncesense_encryption\solve.py`.

## 2026-07-23 - Neon Core

- class/params: 16-byte block cipher over `GF(257)`: byte matrix is cubed elementwise, then encrypted as `C = K*S(P)*L + T`; service provides chosen-plaintext encryption and encrypted flag.
- broken assumption: The nonlinear layer `x^3` is a permutation modulo 257, and everything around it is one fixed affine linear map that chosen plaintexts can learn and invert.
- chain: query baseline block `A`*16, query 16 blocks with one byte changed to `B`, divide each ciphertext delta by `B^3-A^3` to recover the 16x16 linear map columns, invert the matrix modulo 257, decrypt each flag block as `S(P)=S(A)+L^{-1}(C-C_A)`, then apply `x^171` and PKCS#7 unpad.
- result: `HTB{420843fd474e6c31996d16c144a0384f}`.
- what cost time: the remote label differed from the local source (`Encrypted configuration (hex)`), and occasional socket drops required retrying the whole same-connection oracle-learning attempt.
- takeaway: For SPN-looking ciphers with a public/permutation S-box and a chosen-plaintext oracle, treat the surrounding layers as an affine map; baseline-plus-basis queries can recover the full block transform without factoring it into its original matrices.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-23\kal\outputs\crypto_neon_core\solve.py`.

## 2026-07-24 - xorxorxor

- class/params: 4-byte repeating XOR key from `os.urandom(4)`, with only the encrypted flag printed as hex.
- broken assumption: A short repeated XOR key is vulnerable to known-prefix recovery; the `HTB{` flag wrapper gives all four key bytes.
- chain: parse ciphertext, recover key as `ciphertext[:4] xor b"HTB{"`, repeat the key across the ciphertext, and validate printable plaintext ending in `}`.
- result: `HTB{rep34t3d_x0r_n0t_s0_s3cur3}`.
- takeaway: For fixed short XOR keys, try common CTF flag prefixes first; if the prefix length covers the key length, decryption is direct and should be checked with the closing brace/printability.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-24\wsl\work\solve_xorxorxor.py`.

## 2026-07-24 - Infosekurus Query

- class/params: RSA passcode oracle over fixed moduli/exponents plus a custom AES-based Merkle-Damgard-style keyed hash used for 2FA tokens.
- broken assumption: One RSA option leaks `phi` for `e = 8192`, allowing factorization and small root enumeration; the 2FA hash is length-extension vulnerable when the attacker embeds the correct glue padding in the chosen answer.
- chain: query public key choice 6, factor `N` from `phi`, enumerate `x^8192 = c mod p,q` by repeated square roots and CRT to recover `s3cr3t`; query option 2 on `passcode || 10*00` until the random XOR mask is zero, detected by a duplicate digest; authenticate with `answer = 10*00 || glue_padding`, length-extend the duplicate digest over each 5-byte random-value candidate, recover the value matching the printed token, and submit it.
- result: `HTB{71b400ad639f24e9934ae60510afbe05}`.
- what cost time: option 2's random mask looked like noise at first, but a zero-heavy prefix makes an unmasked digest repeat often enough to detect probabilistically.
- takeaway: For prefix-keyed iterative hashes, chosen data can include glue padding to turn a normal digest into an extension state; when an input randomizer has a high-probability zero-mask case, duplicate digests can identify the clean oracle response.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-24\wsl\outputs\solve_infosekurus_query.py`.

## 2026-07-24 - POPO

- class/params: Paillier-like encryption with `gm = (n+1)^FLAG mod n^2`, one reused randomizer `r`, and an optimization path that treats later positive messages as already exponentiated local terms.
- broken assumption: Reusing the Paillier randomizer and accepting raw optimized local terms leaks the mask `r^n`; after division, the precomputed standard-base flag term is directly `1 + FLAG*n`.
- chain: query encrypt(1) once to enable optimization, query encrypt(1) again to obtain `r^n`, query encrypt(0) to obtain `gm*r^n`, invert the mask modulo `n^2`, recover `gm`, and decode `(gm - 1)//n`.
- result: `HTB{c6f11fd4d71ec8a3fe84ffab4000342a}`.
- takeaway: In Paillier, nonce/randomizer reuse turns ciphertext ratios into plaintext-term ratios; with `g = n+1`, an exposed unmasked `(n+1)^m` term reveals `m` by a single division by `n`.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-24\wsl\outputs\solve_popo.py`.

## 2026-07-24 - Remeeting the Wheel

- class/params: RSA encrypts an AES key integer `k = key1 * key2`, where each factor is a random integer in `[2^20, 2^21]`; AES uses `sha256(str(k))` in ECB mode.
- broken assumption: Textbook RSA is multiplicative, and splitting the small AES key into two equal-sized factors enables a meet-in-the-middle search on `key1^e * key2^e = c mod n`.
- chain: build a table of `candidate^65537 mod n` for all 20-bit-range candidates, scan the same range for `c * inverse(candidate^e) mod n`, recover `key1 = 1401735`, `key2 = 1997695`, derive `k = 2800239000825`, and decrypt AES-ECB with `sha256(str(k))`.
- result: `HTB{b3tt3r_m33t_1n_r34l_l1f3_t0_t3ll_th3_s3cr3t_th4n_us3_unp4dd3d_R54!}`.
- takeaway: When a textbook RSA plaintext is a product of small independent factors, use RSA multiplicativity for a meet-in-the-middle attack instead of factoring `n` or brute-forcing the full product range.
- solve: `C:\Users\gh0st69\Documents\Codex\2026-07-24\wsl\outputs\solve_remeeting_the_wheel.py`.

## 2026-07-24 - Aliens

- class/params: AES-ECB oracle with fresh random key per request; custom padding aligns using Python string length before UTF-8 encoding.
- broken assumption: character-count padding and byte-count block encryption disagree for multibyte input, allowing attacker-controlled flag alignment inside a single ECB encryption.
- chain: send candidate dictionary blocks plus `�` alignment bytes, compare equal ciphertext blocks within the same response, recover the flag byte-by-byte, and reconnect/back off for endpoint rate limits.
- result: `HTB{852096f4ee3eabf7fcf90a75a6c74313}`.
- takeaway: Fresh ECB keys still leak equality inside one message; if padding counts characters but AES sees bytes, multibyte characters create a practical alignment oracle.
- solve: `C:\Users\gh0st69\Documents\Codex\solved-challenges\crypto-ctf\crypto_aliens\solve.py`.

## 2026-07-24 - crypto_false_witness

- class/params: attacker chooses `G` before `PK = (G^s0, G^s1)` is generated; oracle returns either a random 256-bit integer for key bit 0 or one of the two PK values for key bit 1; AES-ECB ciphertext is encrypted under the hidden 256-bit key.
- broken assumption: PK outputs remain indistinguishable from random even when the attacker controls the group generator/base.
- chain: submit `G = P - 1`, collapsing `G^s mod P` to `1` or `P-1`; query offsets 0..255; classify oracle outputs in `{1, P-1}` as key bit 1 and all others as key bit 0; rebuild the AES key and decrypt the ECB ciphertext.
- result: `HTB{___l34k1ng_b1ts_0n3_by_0n3___}`.
- what cost time: the service buffered menu output after the initial generator prompt; pipelining all oracle queries and reading the final transcript avoided waiting on prompts that did not arrive.
- takeaway: If a protocol lets the attacker choose an exponentiation base/generator before secrets are committed, try small-order elements; a hidden branch that returns exponentiations may collapse into a tiny-set distinguisher.
- solve: `C:\Users\gh0st69\Documents\Codex\solved-challenges\crypto-ctf\crypto_false_witness\solve.py`.

## 2026-07-24 - crypto_fractured_seal

- class/params: 2048-bit RSA with `e = 65537`; `flag.enc` is textbook RSA; private PEM is damaged with masked base64 but leaves DER-aligned islands.
- broken assumption: Masking most PEM characters does not erase structured DER leaks; intact base64 quads reveal nearly all of `n` and 72 high bytes of one 1024-bit prime.
- chain: decode intact base64 quads, map DER offsets, recover all but one byte of `n`, reduce that byte to four candidates from the next base64 character, extract the MSBs of `q`, run univariate Coppersmith for the 448 unknown low bits, reconstruct `d`, and decrypt.
- result: `HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}`.
- takeaway: For damaged RSA PEMs, map known base64 back to DER before giving up; high bits of a prime beyond the half-prime threshold are enough for Coppersmith partial-factor recovery.
- solve: `C:\Users\gh0st69\Documents\Codex\solved-challenges\crypto-ctf\crypto_fractured_seal\solve.py`.

## Misdirection — ScriptCTF 2025, 2026-08-08
- **Class:** classical encoding — 115-bit Bacon cipher.
- **Broken assumption:** the binary-looking artifact was assumed to be byte data; its length is deliberately divisible by five, not eight.
- **Chain:** count 115 bits → split into 23 five-bit values → decode using the original 24-character Bacon alphabet (I/J and U/V merged) → `SCRIPTCTFNOTWHATITSEEMS` → `scriptCTF{not_what_it_seems}`.
- **What was new / cost time:** direct 8-bit decoding produced non-printable bytes; factorizing the bit length immediately identified the intended grouping.
- **Reusable takeaway:** binary-looking data that is not byte-aligned may be a five-bit classical cipher; test Bacon decoding whenever its length is a multiple of five and group values fit the alphabet.
- **Artifacts:** `C:\Users\gh0st69\Documents\Codex\solved-challenges\crypto-ctf\misdirection\solve.py`.
### Correction — Misdirection
The derived text is `SCRIPTCTFNOTWHATITSEEMS`; preserve the body exactly. The verified flag is `scriptCTF{notwhatitseems}` (no inferred underscores).