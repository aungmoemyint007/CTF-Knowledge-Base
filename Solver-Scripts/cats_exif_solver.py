#!/usr/bin/env python3
import argparse
import base64
import re
from PIL import Image

def solve(path):
    with Image.open(path) as im:
        raw = im.getexif().get_ifd(34665)[37510]
    if not isinstance(raw, bytes) or not raw.startswith(b'ASCII\x00\x00\x00'):
        raise ValueError('Expected ASCII EXIF UserComment')
    encoded = raw[8:]
    decoded = base64.b64decode(encoded, validate=True)
    if base64.b64encode(decoded) != encoded or not re.fullmatch(rb'HVM\{[^{}]+\}', decoded):
        raise ValueError('Flag verification failed')
    return decoded.decode('ascii')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('image')
    print(solve(parser.parse_args().image))
