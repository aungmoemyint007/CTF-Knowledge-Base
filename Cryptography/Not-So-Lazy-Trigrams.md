# Not-so-lazy-trigrams

LA CTF 2026 adaptation by pstorm (MIT, ACM at UCLA). Cryptography, 100 points.

## Recognition

The Cartesian product preserves each letter position. Split letters by index modulo three. Ignore punctuation when advancing the index, including underscores. Score the interleaved plaintext because adjacent English letters span different keys.

## Recovery

An unconstrained four-letter frequency search produced nonsense. Anchor the final zjlel prefix to lactf, retain those assignments, and try random within-key swaps. Simulated annealing with English documentation as training text recovered a coherent passage on circular polarization. Unseen key assignments can vary.

Run the search on Linux with the original ciphertext named ct.txt. Inspect the last improving candidate. Corpus differences can change results.

```sh
g++ -O3 Solver-Scripts/trigram_search.cpp -o tri
(cat /usr/share/common-licenses/* /usr/share/doc/*/README; zcat /usr/share/man/man1/*.gz) | ./tri ct.txt
python3 Solver-Scripts/trigram_decode.py ct.txt
```

## Evidence

The Python replay uses recovered keys. Re-encryption matches all 1349 bytes. This checks consistency, while readable English supports the key choice. Original spaces and case were discarded. Platform acceptance unknown.

`lactf{still_too_lazy_to_write_a_plaintext_so_heres_a_random_wikipedia_article}`

SHA-256

```
c518a87f81f48363307b1d97ce5dc577186cef14503a58e4efe9ac2efb8ab477  upload/chall (4).py
3de99d9a4c650305a400bb08af23a41fcff82ea61bb51b4ef6c7f833e43f2a18  upload/ct (2).txt
```