# Budget-bag · Cryptography · 100 points

Adapted from freed's LA CTF 2024 challenge (ACM at UCLA, MIT). Private practice notes.

## Recognition and recovery

Fit y² − x³ = ax + b modulo p. Both coefficients vanish. Check the discriminant before attempting discrete logs. This cusp admits the additive coordinate u=x/y on smooth finite points. A nodal singularity needs a different map.

The target satisfies sum(k_i u_i) = u_target modulo p. Each ASCII coefficient is below 1024. Embed the 17 weights, target and modulus in a lattice. A short row with target marker ±1024 and zero residue gives candidate coefficients after sign normalization. Check bounds and the equation before decoding the low bytes.

## Reproduce

Run `python -m pip install sympy==1.14.0` then `python Solver-Scripts/budget_bag.py output.txt`. Pure Python SymPy initially raised AssertionError during LLL. The standalone solver uses exact integer floor for rounding. LLL need not recover a solution on every instance.

## Verification

Replaying all 17 coefficients with the original scalar_mult and point addition reproduced both target coordinates. The generator supplies the wrapper. Platform acceptance unknown.

`lactf{im_w4y_t00_br0k3!}`

## SHA-256

```
8fe19c110cab9d14f7c79fb4cfb656676094f211327b3506b1c5f9807ad626fc  upload/main.py
c52546dbf5ecbfe9596560214685fc6ea41697ffe830c331b14368edf5de52bf  upload/output.txt
```
