# Local Crypto CTF Tooling

## SageMath

SageMath is installed in Kali WSL through Miniforge/Mamba.

- Environment: `sage`
- Verified version: `SageMath version 10.7, Release Date: 2025-08-09`
- Verified command: `sage -c 'print(2 + 2)'` prints `4`

Use from Kali WSL:

```bash
mamba activate sage
sage --version
sage solve.sage
sage -python solve.py
```

Use without activating:

```bash
mamba run -n sage sage solve.sage
mamba run -n sage sage -python solve.py
```

Reach for Sage first for Coppersmith/small roots, lattices/LLL, polynomial rings, finite fields, elliptic curves, discrete logs, CRT-heavy algebra, and other symbolic/modular crypto work.
