import secrets
import string


def generate_password(length: int = 16, use_symbols: bool = True) -> str:
    """
    Generate a cryptographically secure random password.

    Uses secrets.choice (backed by os.urandom) rather than random,
    making it suitable for security-sensitive use.
    """
    alphabet = string.ascii_letters + string.digits
    if use_symbols:
        alphabet += "!@#$%^&*()-_=+[]{}|;:,.<>?"

    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        # Enforce at least one character from each required group
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_symbol = any(c in string.punctuation for c in password) if use_symbols else True
        if has_upper and has_lower and has_digit and has_symbol:
            return password
