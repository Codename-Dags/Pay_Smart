from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os, base64


def derive_key(password: str, salt: bytes) -> bytes:
    kdf = Scrypt(
        salt=salt,
        length=32,  # 32 bytes = 256-bit AES key
        n=2**14,  # CPU/Memory cost (Adjust higher if you can)
        r=8,
        p=1,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_aes_gcm(plaintext: bytes, password: str, aad: bytes | None = None) -> str:
    """
    Returns a JSON String with base64 fields: salt, none, ciphertext.
    AESGCM ciphertext already includes the auth tag at the end.
    """

    salt = os.urandom(16)  # store this with the ciphertext
    key = derive_key(password, salt)
    nonce = os.urandom(12)  # 12 bytes recommended for GCM; NEVER reuse with same key

    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, aad)  # returns ciphertext||tag
    blob = {
        "kdf": "scrypt",
        "alg": "AES-256-GCM",
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "aad": base64.b64encode(aad).decode() if aad else "",
        "ciphertext": base64.b64encode(ciphertext).decode(),
    }
    return "::".join(blob.values())


def decrypt_aes_gcm(blob: str, password: str) -> bytes:
    data = blob.split("::")
    salt = base64.b64decode(data[2])
    nonce = base64.b64decode(data[3])
    aad = base64.b64decode(data[4]) if data[4] else None
    aad = None if aad == b"" else aad
    ciphertext = base64.b64decode(data[5])

    key = derive_key(password, salt)
    aesgcm = AESGCM(key)
    final_decrypt = aesgcm.decrypt(nonce, ciphertext, aad).decode("utf=8")

    return final_decrypt
