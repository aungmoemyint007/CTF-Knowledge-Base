from pathlib import Path
import sys

d = Path(sys.argv[1]).read_bytes()[0x7020:]
if len(d)<17 or not 1<=d[16]<=len(d)-17:
    raise ValueError("Invalid layout")
k=(0x909743b39ae9d141).to_bytes(8,"little")
h=0x811c9dc5
for x in d[:16]:
    p=h^x
    h=p*0x1000193&0xffffffff
if p==0xede6c641:
    raise ValueError("Alternate branch")
f=bytes(((d[17+i]+121*i)&255)^d[8+i%8]^k[i%8] for i in range(d[16]))
if any(((c^d[8+i%8]^k[i%8])-121*i-d[17+i])%256 for i,c in enumerate(f)):
    raise ValueError("Validation failed")
print(f.decode("ascii"))
