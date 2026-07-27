import hashlib

def hash_password(password: str) -> str:
    """Helper stub for hashing passwords using SHA-256 (or bcrypt)."""
    return hashlib.sha256(password.encode('utf-[8]')).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Helper stub for verifying passwords."""
    return hash_password(plain_password) == hashed_password
