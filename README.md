# CLI Password Vault

A terminal-based encrypted password manager built in Python. All passwords are stored **locally** in an AES-256 encrypted file — no cloud, no accounts, no tracking.

---

## How it works

When you run `vault init`, you choose a master password. The app uses **PBKDF2 with SHA-256** (480,000 iterations) to derive a 32-byte encryption key from that password, then uses **AES-256 (via Fernet)** to encrypt all your entries in a single `.vault.enc` file stored in your home directory.

Every time you access the vault, the key is re-derived from your master password on-the-fly. If the password is wrong, decryption fails — the vault file itself reveals nothing.

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/cli-password-vault.git
cd cli-password-vault
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## Usage

### Create your vault
```bash
python vault.py init
```

### Add a password
```bash
python vault.py add github
```

### Get a password (copies to clipboard, clears after 30s)
```bash
python vault.py get github
```

### List all entries
```bash
python vault.py list
```

### Delete an entry
```bash
python vault.py delete github
```

### Generate a strong password (without saving)
```bash
python vault.py generate --length 20
python vault.py generate --no-symbols
```

---

## Security design

| Concern | How it's handled |
|---|---|
| Password storage | AES-256 encryption via Fernet |
| Key derivation | PBKDF2-SHA256, 480,000 iterations |
| Brute-force resistance | High iteration count slows offline attacks |
| Clipboard safety | Auto-cleared after 30 seconds |
| No plaintext on disk | Salt file + encrypted vault only |
| Random password gen | `secrets` module (cryptographically secure) |

### What this vault protects against
- Anyone accessing your machine without the master password
- Reading the vault file directly (it's encrypted)

### What it does NOT protect against
- Keyloggers capturing your master password
- A compromised Python environment
- Forgetting your master password (no recovery mechanism)

---

## Project structure

```
cli-password-vault/
├── vault.py          ← CLI entry point (Click commands)
├── crypto.py         ← Key derivation + AES encrypt/decrypt
├── storage.py        ← Read/write the encrypted vault file
├── generator.py      ← Cryptographically secure password generator
├── requirements.txt
└── README.md
```

---

## License

MIT
