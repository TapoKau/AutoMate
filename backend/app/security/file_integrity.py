import hashlib
import hmac
from pathlib import Path

CHUNK_SIZE = 65536

def generate_file_hash(file_path: str) -> str:

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError("Document does not exist")

    sha256 = hashlib.sha256()

    with path.open("rb") as document:

        while chunk := document.read(CHUNK_SIZE):
            sha256.update(chunk)

    return sha256.hexdigest()

def verify_file_integrity(
    file_path: str,
    expected_hash: str
) -> bool:

    current_hash = generate_file_hash(file_path)

    return hmac.compare_digest(
        current_hash,
        expected_hash
    )