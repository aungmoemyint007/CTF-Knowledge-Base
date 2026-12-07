# Selamat pagi

LA CTF 2024 by AVDestroyer, ACM at UCLA. MIT per prompt. Authorized cryptography practice, 100 points.

Input SHA-256 `ec90440f203bfa611333045f83e345653ced352486bfc7922bbf733cf24de72b`

Run `python Solver-Scripts/la_selamat_pagi.py message.txt` using Python 3. The solver applies challenge-specific guesses and prints the unique flag.

## Recover the mapping

The six-letter word kqkbkx has the pattern ABACAD, matching Indonesian adalah. The opening Efe fits Ini. Test akfs as yang and bkvim as the known lactf prefix. The title supplies two additional probable words inside the braces. Extend the mapping with Indonesian words that fit the remaining gaps, including sempurna and bendera.

Reject guesses when one cipher letter needs two meanings or two letters decode identically. With only three lines, single-letter frequency rankings are unreliable. No brute force was needed.

## Verification

All observed letters are covered. The decoded sentence explicitly introduces the flag in Indonesian. The inverse mapping reproduces the full input including capitalization and punctuation. A round trip alone cannot establish linguistic correctness. Platform acceptance unknown.
