#!/usr/bin/env python3
"""Recover the LCG challenge flag from an authorized handout."""
import argparse
import re
from math import gcd, prod
from functools import reduce
from zipfile import ZipFile
from sympy import isprime
from cryptography.hazmat.primitives.serialization import load_pem_public_key

def solve(path):
    with ZipFile(path) as z:
        def read(name):
            if z.getinfo(name).file_size > 1_000_000:
                raise ValueError("Oversized member")
            return z.read(name)
        source = read("generate.py")
        match = re.search(rb"(?m)^\s*seed\s*=\s*(\d+)\s*$", source)
        if not match:
            raise ValueError("Missing seed")
        seed = int(match.group(1))
        outputs = list(map(int, read("dump.txt").split()))
        key = load_pem_public_key(read("public.pem")).public_numbers()
        ct = int.from_bytes(read("flag.txt"), "little")
    if len(outputs) != 6:
        raise ValueError("Expected six leaked outputs")
    x = [seed] + outputs
    delta = [v-u for u,v in zip(x,x[1:])]
    m = reduce(gcd, (abs(delta[i+2]*delta[i]-delta[i+1]**2)
                     for i in range(len(delta)-2)))
    if m <= max(outputs):
        raise ValueError("Invalid candidate modulus")
    a = delta[1]*pow(delta[0], -1, m) % m
    c = (outputs[0]-a*seed) % m
    if not all((a*u+c)%m == v for u,v in zip(x,x[1:])):
        raise ValueError("LCG replay failed")
    state = seed
    primes = []
    indices = []
    for i in range(1, 100_001):
        state = (a*state+c)%m
        if state.bit_length() == 512 and isprime(state):
            primes.append(state)
            indices.append(i)
            if len(primes) == 8:
                if prod(primes) == key.n:
                    break
                if prod(primes).bit_length() <= 4096:
                    raise ValueError("Accepted batch does not match public key")
                primes.clear()
                indices.clear()
    if len(set(primes)) != 8 or prod(primes) != key.n:
        raise ValueError("Factor recovery failed within iteration limit")
    if not 0 <= ct < key.n:
        raise ValueError("Ciphertext outside RSA domain")
    phi = prod(p-1 for p in primes)
    d = pow(key.e, -1, phi)
    pt = pow(ct,d,key.n)
    if pow(pt,key.e,key.n) != ct:
        raise ValueError("RSA round-trip failed")
    flag = pt.to_bytes((pt.bit_length()+7)//8, "big")
    if not re.fullmatch(rb"(?:HVM|CTF)\{[^{}]+\}", flag):
        raise ValueError("Unexpected flag format")
    print("Prime indices:", indices)
    print("Verified modulus and ciphertext round-trip")
    return flag.decode("ascii")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_file")
    print(solve(parser.parse_args().zip_file))
