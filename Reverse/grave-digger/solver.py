from pathlib import Path
import sys
d=Path(sys.argv[1]).read_bytes()[0x8020:]
if len(d)<17 or not 1<=d[16]<=len(d)-17:
    raise ValueError("Invalid layout")
h=0x811c9dc5
for x in d[:16]:
    p=h^x
    h=p*0x1000193&0xffffffff
if p==0xede6c641:
    raise ValueError("Alternate branch")
k=(0xb65e547a3f81a001).to_bytes(8,"little")
f=bytes(((d[17+i]+23*i)&255)^d[8+i%8]^k[i%8] for i in range(d[16]))
if any(((c^d[8+i%8]^k[i%8])-23*i-d[17+i])%256 for i,c in enumerate(f)):
    raise ValueError("Validation failed")
print(f.decode("ascii"))
