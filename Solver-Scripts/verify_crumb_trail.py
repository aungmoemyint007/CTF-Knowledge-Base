"""Offline verification of recorded TUCTF Crumb Trail vectors."""
from hashlib import sha256
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

def verify():
    key = sha256(b"482143").digest()[:16]
    cipher = Cipher(algorithms.AES(key), modes.ECB())
    enc = cipher.encryptor()
    known = enc.update(b"TESTTESTTESTTEST") + enc.finalize()
    if known != bytes.fromhex("0f04be8032d87f4b4084e12b2c82300c"):
        raise ValueError("Known ciphertext mismatch")
    dec = cipher.decryptor()
    plain = dec.update(bytes.fromhex("a525aafbfeacf687ea53dea72b070011045fe1de04fafd45a48039c3a3c2b26b")) + dec.finalize()
    pad = plain[-1]
    if not 1 <= pad <= 16 or plain[-pad:] != bytes([pad]) * pad:
        raise ValueError("Invalid PKCS#7 padding")
    token = plain[:-pad]
    if not token.startswith(b"TUCTF{") or not token.endswith(b"}"):
        raise ValueError("Unexpected token framing")
    check = cipher.encryptor()
    if (check.update(plain) + check.finalize()).hex() != "a525aafbfeacf687ea53dea72b070011045fe1de04fafd45a48039c3a3c2b26b":
        raise ValueError("Flag ciphertext round-trip mismatch")
    return token.decode("ascii")

if __name__ == "__main__":
    print(verify())
