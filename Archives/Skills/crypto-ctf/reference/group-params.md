# Group Parameter Attacks

## Attacker-Controlled Generator/Base

When a service lets the attacker choose a generator or exponentiation base before secret-dependent values are computed, test small-order elements before trying discrete log machinery.

Recipe:

1. Check whether the service accepts values like `P - 1`, `0`, `1`, or known small-subgroup generators.
2. If `G = P - 1` is accepted modulo an odd prime `P`, then `G^x mod P` is always `1` for even `x` or `P - 1` for odd `x`.
3. If one protocol branch returns `G^secret` and another returns random-looking integers, classify outputs by membership in the tiny subgroup.
4. Use the branch classification as a bit/key/plaintext oracle, then replay the final encryption/decryption step normally.

Example: `crypto_false_witness` accepted `G = P - 1`; oracle outputs in `{1, P - 1}` meant AES key bit `1`, while other 256-bit integers meant key bit `0`.
