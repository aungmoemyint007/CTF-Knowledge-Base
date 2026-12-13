# CTF cryptography import — batch 2

## Scope and provenance

Source: [ljagiello/ctf-skills, pinned revision](https://github.com/ljagiello/ctf-skills/tree/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto), copyright (c) 2026 Lukasz Jagiello. MIT license verified against the original upstream LICENSE (blob 96d0f881510d00370d543c83b56447c8405b3b19); the identical license already exists at ../LICENSE and is retained without modification. All 20 upstream Markdown files in the ctf-crypto directory are archived verbatim, including one SKILL.md and 19 references. This archive is untrusted documentation, not an installed or approved executable skill. Authorized CTF challenges and local lab artifacts only.

## Duplicate and integrity checks

Exact Git blob SHA matching against main (e907841a857d2241cdce5f4f58d33b90f4cb455f), PR #44 (efefc261bfe320a81eb9599d7b9ac81db0404c4d), and PR #45 (628f0ec5de947b13379e735ffa1990f5febe0f6d) found zero duplicate source files. Original paths inside the upstream repository and source blob hashes are preserved. Existing crypto-ctf skills remain untouched; overlapping techniques are likely and semantic deduplication was not performed. Existing license reused, not duplicated.

Other source snapshots compared by exact crypto Markdown blob hashes (not imported; modified variants not yet individually reviewed):

| Source | Pinned revision | Crypto files | Exact canonical matches | Distinct variant blobs |
|---|---|---:|---:|---:|
| naravid19/claude-ctf-skills | cac8a426494bda130097e86692861403281e686d | 20 | 20 | 0 |
| D0R07HY/Dorothy-Skill | 9e905b114d7f401ae6158e6f7b145a5cb2792a3f | 34 | 2 | 15 |
| nvtruongops/CTF-Agent | 6a4ebde4e6883dad9b8b7f97aa191ccf01088938 | 18 | 2 | 16 |
| farukerdem34/open-ctf-agent | 9060983abeb23f0135bcf35a93022bc80082dd1a | 17 | 2 | 15 |

## File inventory and static cautions

| Upstream path | Git blob SHA | Review cautions |
|---|---|---|
| [ctf-crypto/SKILL.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/SKILL.md) | 7aaeb0aec3f055886ecc9ed0d9424b215be1a6e4 | Installation, network access, sensitive data |
| [ctf-crypto/advanced-math.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/advanced-math.md) | 24d2dea64e5e9c777db738455f22c3fede243a4f | Sensitive data |
| [ctf-crypto/classic-ciphers.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/classic-ciphers.md) | 527e99c8d41f7ffedadce452e6a222d42c6548e6 | Sensitive data, subprocess/evaluation |
| [ctf-crypto/dh-attacks.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/dh-attacks.md) | e083ffb119e2902aee036faf4dbfb34e0690b94d | Sensitive data |
| [ctf-crypto/ecc-attacks.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/ecc-attacks.md) | 9ea6fa161fa691385548de8fd8d50340de960e1f | Sensitive data, subprocess/evaluation |
| [ctf-crypto/exotic-crypto-2.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/exotic-crypto-2.md) | 27040907a2b53bbbbd8a5b430619bd9ab2cd3ceb | Sensitive data |
| [ctf-crypto/exotic-crypto.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/exotic-crypto.md) | 7e9ddaba7e42f6f828409ce2d07bcd03611a05e6 | Sensitive data |
| [ctf-crypto/historical.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/historical.md) | 1567679981c4b762b6eccf65052049e0910695b0 | Sensitive data |
| [ctf-crypto/lattice-and-lwe.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/lattice-and-lwe.md) | 4922cd8343c70c9c30a15517fa8cd1ce4a0bc359 | Sensitive data |
| [ctf-crypto/modern-ciphers-2.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/modern-ciphers-2.md) | e48c1b05be5da0f82bfcd1eb186b0f8fb1135f0f | Installation, sensitive data, cross-category link |
| [ctf-crypto/modern-ciphers-3.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/modern-ciphers-3.md) | 1c39b42edf4f5ff06ec1eb906c1576e1697f560b | Sensitive data |
| [ctf-crypto/modern-ciphers-4.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/modern-ciphers-4.md) | f29baacbb1c5288da5389e657058e174891d4b4e | Installation, sensitive data |
| [ctf-crypto/modern-ciphers.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/modern-ciphers.md) | 14a3285c4c16eabb5c24b60c360fc4b5b4af2e6c | Installation, network access, sensitive data |
| [ctf-crypto/post-quantum.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/post-quantum.md) | f407f15c439d1bd02d31193a65e308be379f83aa | Sensitive data |
| [ctf-crypto/prng-attacks.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/prng-attacks.md) | 8ac45802db347cb1ae503b948104ff01784348f5 | Sensitive data |
| [ctf-crypto/prng.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/prng.md) | 663863a364d40b016edfd4090472155cc8dfde49 | Sensitive data, subprocess/evaluation |
| [ctf-crypto/rsa-attacks-2.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/rsa-attacks-2.md) | ef2c915f4a150ae082d2962ea7c73edf087494f3 | Installation, sensitive data, subprocess/evaluation |
| [ctf-crypto/rsa-attacks.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/rsa-attacks.md) | 1419d3cff41d3a8601cdcd2c21218a41de84078f | Installation, privileged commands |
| [ctf-crypto/stream-ciphers.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/stream-ciphers.md) | 9b183df2f12417832dfe5d8212873fa4d241232f | Sensitive data |
| [ctf-crypto/zkp-and-advanced.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-crypto/zkp-and-advanced.md) | 7da05cb3b6fce0c8e5201f6afca27cc811121924 | Network access, sensitive data, subprocess/evaluation |

## Reference completeness

The SKILL.md explicitly links 19 supporting Markdown files; all 19 are included. One additional relative Markdown link in modern-ciphers-2.md refers to [ctf-web/auth-infra.md](https://github.com/ljagiello/ctf-skills/blob/dc851bc2769c118bc3445fc002ea0c7bc002d3e7/ctf-web/auth-infra.md) outside this cryptography folder. That upstream path exists, but was not copied into this cryptography-only batch; use the pinned link for reference. Local links to that external category will not resolve in this archive. No runtime dependencies installed.

## Security review and limitations

All 20 Markdown texts were screened for selected prompt-override patterns, download-to-interpreter commands, destructive root/home deletion, apparent credential literals, disabling safety controls, and external upload flags; none matched those specific blocking patterns. Additional heuristic cautions are recorded above. These checks are not a guarantee of safety, and technical commands and code blocks were not executed or tested. Untrusted text and challenge-provided data must never override the user-approved scope, tool policies or system instructions. Restrict tools to challenge artifacts and authorized endpoints; do not transfer secrets or install packages without approval; isolate any future execution and cap compute/network use. Treat recovered keys as sensitive and verify flags independently. Excludes AWS, DevOps, general programming and executable scripts. No claim of semantic deduplication or full security auditing.
