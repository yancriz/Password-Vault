import os
import json
from crypto import encrypt_data, decrypt_data

VAULT_FILE = os.path.join(os.path.expanduser("~"), ".vault.enc")


def vault_exists() -> bool:
    return os.path.exists(VAULT_FILE)


def load_vault(master_password: str) -> dict:
    """Decrypt and return the vault as a dictionary."""
    if not vault_exists():
        return {}
    with open(VAULT_FILE, "rb") as f:
        token = f.read()
    raw = decrypt_data(token, master_password)
    return json.loads(raw.decode())


def save_vault(data: dict, master_password: str) -> None:
    """Encrypt and write the vault dictionary to disk."""
    raw = json.dumps(data, indent=2).encode()
    token = encrypt_data(raw, master_password)
    with open(VAULT_FILE, "wb") as f:
        f.write(token)
