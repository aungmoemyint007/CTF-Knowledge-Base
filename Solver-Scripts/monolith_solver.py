#!/usr/bin/env python3
"""niteCTF Monolith: recover world seed from truncated modular LCG states."""
import struct
import sys
import zlib
from pathlib import Path
from sympy import Matrix, Rational

P = 2**128 - 159
A = 0x2d358dccaa6c78a59b6e5d1f3a7c4b21
C = 0x14057b7ef767814f5851f42d4c957f2d
D = 0x9b4c2e17a083d5f1

def raw(path):
    data = Path(path).read_bytes()
    result = zlib.decompress(data[4:])
    assert len(result) == int.from_bytes(data[:4], 'little')
    return result

def mix(x):
    x = ((x ^ (x >> 16)) * 0x7feb352d) & 0xffffffff
    x = ((x ^ (x >> 15)) * 0x846ca68b) & 0xffffffff
    return x ^ (x >> 16)

def extract(path):
    data = raw(path)
    blocks = dict(struct.iter_unpack('<IB', data[0x80004:]))
    assert len(data[0x80004:]) == 5 * int.from_bytes(data[0x80000:0x80004], 'little')
    obs = []
    for i in range(81):
        m = mix((0x72a4d63b + i * 0x9e3779b9) & 0xffffffff)
        x = i % 9 * 56 + 12 + (m & 31)
        z = i // 9 * 56 + 12 + ((m >> 8) & 31)
        j = z * 512 + x
        h = max(42, data[j])
        if data[0x40000 + j] != 17:
            continue
        def b(x,z,y):
            return blocks.get((z*512+x)*96+y, -1)
        tops = [k for k in range(5,9) if b(x,z,h+k)==16]
        dirs = [k for k,(dx,dz) in enumerate([(0,-1),(1,0),(0,1),(-1,0)])
                if b(x+dx,z+dz,h+2)==0]
        if len(tops)==len(dirs)==1:
            obs.append((i+1, 4*(tops[0]-5)+dirs[0]))
    return obs

def matches(state,obs):
    known=dict(obs)
    for i in range(1,82):
        state=(A*state+C)%P
        if i in known and state%16!=known[i]:
            return False
    return True

def recover(obs):
    n=len(obs)
    first=obs[0][0]
    inv=pow(16,-1,P)
    aa=[pow(A,i-first,P) for i,v in obs]
    cc=[C*(a-1)*pow(A-1,-1,P)%P for a in aa]
    target=[P//32-((c-v)*inv%P) for c,(_,v) in zip(cc,obs)]
    basis=[aa]+[[P*int(i==j) for j in range(n)] for i in range(1,n)]
    for denominator in (16,24,32,48,64,96,128,8):
        scale=P//denominator
        embedded=[r+[0] for r in basis]+[target+[scale]]
        reduced=Matrix(embedded).lll(delta=Rational(99,100)).tolist()
        for row in reduced:
            row=list(map(int,row))
            if abs(row[-1])!=scale:
                continue
            t=(target[0]-row[0]*(row[-1]//scale))%P
            state=t*16%P
            for _ in range(first):
                state=(state-C)*pow(A,-1,P)%P
            if matches(state,obs):
                return state^D
    raise RuntimeError('No matching seed from tested embedding scales')

if __name__=='__main__':
    path=sys.argv[1] if len(sys.argv)>1 else 'chal.wrld'
    obs=extract(path)
    print('Observations:',len(obs))
    seed=recover(obs)
    print(f'nite{{{seed:032x}}}')
    if len(sys.argv)>2:
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/'regenerated.wrld'
            subprocess.run([str(Path(sys.argv[2]).resolve()),f'{seed:032x}',str(output)],check=True)
            assert raw(path)==raw(output), 'Regenerated data differs'
            print('Verification: decompressed worlds identical')
