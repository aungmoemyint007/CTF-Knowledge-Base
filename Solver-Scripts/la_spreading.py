import re,sys
from pathlib import Path
from flint import fmpz_mod_poly_ctx
src=Path(sys.argv[1]).read_text()
def get(pattern):
    return int(re.search(pattern,src)[1])
p=get(r'# p=(\d+)')
y=get(r'# Share_1=\(1, (\d+)')
a,b,c,d=[get(r'self\.'+k+r' = (\d+)') for k in 'abcd']
n=get(r'THRESHOLD = (\d+)')
R=fmpz_mod_poly_ctx(p)
x=R.gen()
def step(t):
    return ((t*a+b)*t+c)*t+d
def verify(s):
    t=total=s
    for _ in range(n-1):
        t=step(t)%p
        total+=t
    return total%p==y

if len(sys.argv)>2:
    if not verify(int.from_bytes(sys.argv[2].encode(),'big')):
        raise SystemExit('Share mismatch')
    print('Share verified')
    raise SystemExit

t=x
f=x-y
for _ in range(n-1):
    t=step(t)
    f+=t
print(f.degree(),flush=True)
for root,_ in f.roots():
    s=int(root)
    if not verify(s):
        raise ValueError("Share mismatch")
    raw=s.to_bytes((s.bit_length()+7)//8,"big")
    if raw.startswith(b"lactf{") and raw.endswith(b"}"):
        print(raw.decode(),flush=True)
