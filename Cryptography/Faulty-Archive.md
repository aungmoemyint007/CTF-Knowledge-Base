# Cryptography knowledge: RSA shared prime factors
## Case: Faulty Archive (TUCTF)
- Evidence: archive.b64 contains a JWT pointing to portal.log; its Base64 debug payload contains a second RSA modulus. public.pem is plain n/e text, not PEM encoding.
- Detection: compute gcd(n1,n2); a proper nontrivial divisor exposes a factor. Identical moduli or gcd=1 do not establish this attack.
- Recovery: q=n1//p; for distinct prime factors, phi=(p-1)*(q-1); d=pow(e,-1,phi); m=pow(c,d,n1). Convert integer to big-endian bytes.
- Verification: re-encryption matched original ciphertext. Platform acceptance not tested.
- Failed attempts: OpenSSL PEM parsing failed because the file is plain text; xxd unavailable. Python parsing and Base64 decoding worked.
- Reproduce: python3 Solver-Scripts/faulty_archive_solver.py archive.zip
- Defensive lesson: use vetted key generation with strong entropy; audit historical moduli for shared factors, revoke affected keys, and remove sensitive archival/debug data. Public keys need not be secret; shared primes are the cryptographic failure.
- Archive SHA256: 8406e568042390c7278d494b217515106f6c0f9722a180f90789430d67d54f78
- Solver rerun locally: successful. Archive and flag omitted from Git.

## Case: Five Brothers (HVM)
- Category: Cryptography, 200 points; authorized team-specific CTF handout.
- Artifact: ZIP containing keys.txt; SHA256 88c6e8408fdfd5db5ad8390b861adcc4642f72ee78aba82f5370cb14b91473e3.
- Detection: five public moduli and a sharing hint; enumerate all 10 unordered pairs using itertools.combinations and math.gcd. Only brothers 2 and 4 share a proper 512-bit factor.
- Recovery: use the shared factor to reconstruct the target private exponent and decrypt textbook RSA; re-encryption reproduced the supplied ciphertext. Platform acceptance unconfirmed.
- Reproduce: python3 Solver-Scripts/five_brothers_solver.py five-brothers.zip (Python 3.8+, standard library).
- Failed attempts: none needed. Do not confuse shared-prime recovery with the common-modulus attack. Identical moduli and GCD=1 are not proper shared factors. For large collections consider batch GCD.
- Solver tested locally; personal handout and flag omitted from Git.
