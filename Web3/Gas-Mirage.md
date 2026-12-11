# Web3 knowledge entry — Gas Mirage

## Verified input and result

Use the supplied runtime as an already-deployed contract. Send a zero-value call with calldata `0x0bb80fe4b3b7eb00`, transaction gas limit 29508, and an empty access list. The offline opcode replay records inner RETURN, outer GAS 3001, LOG0 containing `nite{b0ul3vard_0f_br0k3n_0pc0de5}`, then outer STOP. Verification used a handout-specific interpreter. No live submission or full-client receipt was involved.

## Derivation

1. Interpret the eight calldata bytes as two big-endian 32-bit integers, A and B. The outer frame writes a word at offset 32 × (A & 1023). That expands memory to n = (A & 1023) + 1 words.
2. Subtract the two GAS readings around MSTORE. The difference is 8 + 3n + floor(n²/512), including SWAP2, MSTORE, and the second GAS. The low 16 bits of A XOR this difference XOR 0x1ce0 must equal the useful JUMPDEST, 0x48. Enumerating 16 bits gives 0x0fe4.
3. Choose 3000 for the high half of A and zero for the last byte of B. This skips the inner countdown. The inner comparison then requires B >> 8 = (A XOR (A >> 8)) & 0xffffff.
4. After the self-call, the sampled gas must be strictly between 3000 and 3016. The input has seven nonzero bytes and one zero byte, so intrinsic gas is 21116. Replay the outer frame starting with transaction limit minus intrinsic gas. At limit 29508 the sample is 3001.
5. The log uses Ethereum Keccak-256. Hash the low half of A encoded as a 32-byte word. XOR the hash with the embedded PUSH32 constant for the first 32 bytes. The final byte is the first byte of Keccak-256 of that original hash XOR 0xcd.

## Reusable checks

- Two GAS instructions around a dynamic memory write can expose memory expansion as an input-dependent value.
- Trace CALLER versus ADDRESS separately in the outer and inner frames. For a self-call the destination is warm, and unused child gas returns to the caller.
- The lower bound is strict. A sampled value of exactly 3000 reverts even when the inner call succeeds.
- STOP returns no flag bytes here. Decode the LOG0 memory slice before STOP.

## Reproduce

Run on Linux with Python 3 and libnettle.so.8 installed.

```sh
python3 Solver-Scripts/gas_mirage_solver.py 'handout (5).zip'
```

Handout SHA-256: `3f6d77c6a2b0a3756af7fe9fe022b00ed171c2398f74d691782713f801e53058`.
