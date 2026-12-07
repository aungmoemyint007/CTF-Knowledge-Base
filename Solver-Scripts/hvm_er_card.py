import sys, zipfile, io, re
from PIL import Image
with zipfile.ZipFile(sys.argv[1]) as z:
    im = Image.open(io.BytesIO(z.read('frame_060v3.png')))
for c in 'RGB':
    row = im.getchannel(c).crop((0,0,im.width,1)).tobytes()
    bits = ''.join(str(v & 1) for v in row)
    n = int(bits[:16],2)
    if 0 < n <= (len(bits)-16)//8:
        flag = int(bits[16:16+n*8],2).to_bytes(n,'big')
        if re.fullmatch(rb'HVM[{][0-9a-f]{24}[}]',flag):
            print(c,n,flag.decode())
            break
else:
    raise ValueError('No matching payload')
