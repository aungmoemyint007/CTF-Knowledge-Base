import re,sys,math,hashlib
from pathlib import Path
src,out=[Path(f).read_text() for f in sys.argv[1:]]
G=tuple(map(int,re.findall(r'Fp\((\d+)\)',src.split('base_point =')[1])[:2]))
A,B=[tuple(map(int,t)) for t in re.findall(r'\((\d+), (\d+)\)',out)]
ct=bytes.fromhex(out.split('Encrypted flag:')[1])
p=math.gcd(*(x*x+y*y-1 for x,y in (G,A,B)))
import sympy as sp
from sympy.ntheory.modular import crt
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.primitives.padding import PKCS7

if not sp.isprime(p) or p%4!=3:
    raise ValueError('Expected prime gcd congruent to 3 modulo 4')
I=(0,1)
def mul(P,Q):
    x,y=P
    u,v=Q
    return ((x*v+y*u)%p,(y*v-x*u)%p)

def power(P,n):
    R=I
    while n:
        if n&1:
            R=mul(R,P)
        P=mul(P,P)
        n//=2
    return R

order=p+1
for q in sp.factorint(order,limit=100000):
    while order%q==0 and power(G,order//q)==I:
        order//=q

def recover(P):
    mods=[]
    residues=[]
    for q,e in sp.factorint(order,limit=100000).items():
        m=q**e
        base=power(G,order//m)
        target=power(P,order//m)
        current=I
        for k in range(m):
            if current==target:
                break
            current=mul(current,base)
        else:
            raise ValueError('No subgroup match')
        mods.append(m)
        residues.append(k)
    n=int(crt(mods,residues)[0])
    if power(G,n)!=P:
        raise ValueError('Public key mismatch')
    return n

x,y=power(B,recover(A))
if (x,y)!=power(A,recover(B)):
    raise ValueError('Shared points differ')
key=hashlib.md5(f'{x},{y}'.encode()).digest()
aes=Cipher(algorithms.AES(key),modes.ECB())
dec=aes.decryptor()
raw=dec.update(ct)+dec.finalize()
unpad=PKCS7(128).unpadder()
flag=unpad.update(raw)+unpad.finalize()
pad=PKCS7(128).padder()
enc=aes.encryptor()
if enc.update(pad.update(flag)+pad.finalize())+enc.finalize()!=ct:
    raise ValueError('Ciphertext mismatch')
print(flag.decode())
