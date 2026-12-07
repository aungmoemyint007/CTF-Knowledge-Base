# 24-static-gates — constrained shortest path and SHA-256 XOR

- Challenge: HVM, 200 points; authorized supplied JSON.
- Artifact SHA-256: 9c4c5bc71a5acad319036b9fc38d2863783f442319e3facc9f5824fb40995ed6.
- Evidence: 255 directed edges; 159 PASS_VERIFIED, 96 STATIC_FIX. Each edge advances one version.
- Method: filter by exact verdict before Dijkstra; preserve predecessor edge identity, reconstruct in forward order, join seal tokens with literal pipe, hash with SHA-256 raw digest, XOR ciphertext with repeating digest bytes.
- Verification: unique 24-edge minimum, each edge costs 2, total 48. All allowed edges cost at least 2, so 48 is also a global lower bound. Recovered HVM-format plaintext and matching XOR round trip. Round trip is not authentication. Platform acceptance unknown.
- Pitfalls: allowing prohibited shortcuts, BFS on weighted edges, losing edge identity for parallel edges, hashing reversed tokens or using hex digest text as key. No failed exploratory attempts necessary.
- Reproduce: python3 Solver-Scripts/static_gates_solver.py c03_gate_graph_event_open_01.json (standard library).
- Generalization: if optimal paths tie, investigate distinct edge sequences. Do not assume a single valid plaintext.
- Defensive lesson: enforce release-gate eligibility before optimization; public route-derived keys are not suitable for confidentiality.
- Original handout and personal flag omitted.
