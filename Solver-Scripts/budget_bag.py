from ast import literal_eval
from pathlib import Path
import sys
p=95773813056613526295315889615423014145567365190638271416026411091272805051097
s,P=[literal_eval(l.split('=',1)[1]) for l in Path(sys.argv[1]).read_text().splitlines() if '=' in l]
def f(t):
    x,y=t
    return (y*y-x**3)%p
a=(f(P[0])-f(P[1]))*pow(P[0][0]-P[1][0],-1,p)%p
b=(f(s)-a*s[0])%p
print(len(P),a,b,(4*a**3+27*b*b)%p)
from sympy import Matrix, QQ
import importlib
lll=importlib.import_module("sympy.polys.matrices.lll")
lll.mfloor=lambda x:x.numerator//x.denominator
def u(t):
    return t[0]*pow(t[1],-1,p)%p
n=len(P)
B=Matrix.eye(n+2)
for i,t in enumerate(P+[s]):
    B[i,n+1]=u(t)*2048
B[n,n]=1024
B[n+1,n+1]=p*2048
for row in B.lll(delta=QQ(99,100)).tolist():
    if abs(row[n])!=1024 or row[-1]: continue
    k=[-v*row[n]//1024 for v in row[:n]]
    if all(0<=v<1024 for v in k) and sum(v*u(t) for v,t in zip(k,P))%p==u(s):
        print(k,'lactf{'+bytes(v%256 for v in k).decode()+'}')
        break
else: raise ValueError('No solution')
