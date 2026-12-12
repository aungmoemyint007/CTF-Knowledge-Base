#!/usr/bin/env python3
"""Solve a verdict-constrained weighted graph and SHA-256 XOR puzzle."""
import argparse
import hashlib
import heapq
import json
from collections import defaultdict
from pathlib import Path

def solve(data):
    graph = defaultdict(list)
    for edge in data["edges"]:
        if edge["verdict"] == "PASS_VERIFIED":
            if edge["cost"] < 0:
                raise ValueError("Dijkstra requires nonnegative costs")
            graph[edge["from"]].append(edge)
    start, target = data["start"], data["target"]
    distance = {start: 0}
    previous = {}
    queue = [(0, start)]
    while queue:
        cost, node = heapq.heappop(queue)
        if cost != distance[node]:
            continue
        if node == target:
            break
        for edge in graph[node]:
            nxt = edge["to"]
            new = cost + edge["cost"]
            if new < distance.get(nxt, float("inf")):
                distance[nxt] = new
                previous[nxt] = edge
                heapq.heappush(queue, (new, nxt))
    if target not in distance:
        raise ValueError("No PASS_VERIFIED route")
    route = []
    node = target
    while node != start:
        edge = previous[node]
        route.append(edge)
        node = edge["from"]
    route.reverse()
    seals = "|".join(edge["seal_token"] for edge in route)
    key = hashlib.sha256(seals.encode("utf-8")).digest()
    ct = bytes.fromhex(data["ciphertext_hex"])
    plaintext = bytes(b ^ key[i % len(key)] for i, b in enumerate(ct))
    if bytes(b ^ key[i % len(key)] for i, b in enumerate(plaintext)) != ct:
        raise ValueError("Round trip failed")
    return distance[target], route, key, plaintext

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handout", type=Path)
    args = parser.parse_args()
    with args.handout.open("rb") as f:
        raw = f.read(8_000_001)
    if len(raw) > 8_000_000:
        parser.error("Handout exceeds size limit")
    cost, route, key, plaintext = solve(json.loads(raw))
    print("Minimum cost:", cost)
    print("Edges:", len(route))
    for edge in route:
        print(edge["from"], "->", edge["to"], edge["seal_token"])
    print("SHA-256:", key.hex())
    print("Plaintext:", plaintext.decode("utf-8"))

if __name__ == "__main__":
    main()
