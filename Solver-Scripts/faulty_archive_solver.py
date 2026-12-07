import base64, math, re, zipfile, sys
with zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else 'archive.zip') as z:
    def read(name):
        with z.open('archive/'+name) as f:
            data=f.read(65537)
            if len(data)>65536: raise ValueError('Input too large')
            return data.decode()
    key=dict(line.split('=',1) for line in read('public.pem').splitlines())
    n,e=int(key['n']),int(key['e'])
    blob=base64.b64decode(re.search(r'payload=(\S+)',read('portal.log')).group(1),validate=True).decode()
    n2=int(dict(line.split('=',1) for line in blob.splitlines())['n'])
    c=int(read('flag.enc'))
p=math.gcd(n,n2)
if not 1<p<n or n%p: raise ValueError('No usable shared factor')
q=n//p
d=pow(e,-1,(p-1)*(q-1))
m=pow(c,d,n)
if pow(m,e,n)!=c: raise ValueError('Verification failed')
print(m.to_bytes((m.bit_length()+7)//8,'big').decode())
