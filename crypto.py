import os
import base64
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet, InvalidToken

SALT_FILE = os.path.join(os.path.expanduser("~"), ".vault_salt")


def get_or_create_salt() -> bytes:
    """Load existing salt or generate a new one."""
    if os.path.exists(SALT_FILE):
        with open(SALT_FILE, "rb") as f:
            return f.read()
    salt = os.urandom(16)
    with open(SALT_FILE, "wb") as f:
        f.write(salt)
    return salt


def derive_key(master_password: str) -> bytes:
    """Derive a 32-byte Fernet key from the master password using PBKDF2."""
    salt = get_or_create_salt()
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480_000,
    )
    return base64.urlsafe_b64encode(kdf.derive(master_password.encode()))


def encrypt_data(data: bytes, master_password: str) -> bytes:
    """Encrypt bytes using the derived key."""
    return Fernet(derive_key(master_password)).encrypt(data)


def decrypt_data(token: bytes, master_password: str) -> bytes:
    """Decrypt bytes. Raises ValueError on wrong password."""
    try:
        return Fernet(derive_key(master_password)).decrypt(token)
    except InvalidToken:
        raise ValueError("Wrong master password or corrupted vault.")
