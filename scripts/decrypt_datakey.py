#!/usr/bin/env python3
import os
import sys
import base64
from typing import Optional

from dotenv import load_dotenv

# Ensure local imports work when executed directly
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from kms_util import get_kms_client, load_env  # noqa: E402


def read_ciphertext_from_env_or_file() -> bytes:
    b64_value: Optional[str] = os.getenv("ENCRYPTED_DATAKEY_B64_VALUE")
    if b64_value:
        return base64.b64decode(b64_value, validate=True)

    b64_path = os.getenv("ENCRYPTED_DATAKEY_B64", "encrypted_datakey.b64")
    bin_path = os.getenv("ENCRYPTED_DATAKEY_BIN", "encrypted_datakey.bin")

    if os.path.exists(b64_path):
        with open(b64_path, "r", encoding="utf-8") as f:
            return base64.b64decode(f.read().strip(), validate=True)

    if os.path.exists(bin_path):
        with open(bin_path, "rb") as f:
            return f.read()

    raise FileNotFoundError("Provide ENCRYPTED_DATAKEY_B64_VALUE or ensure output files exist from encryption step")


def main():
    load_dotenv()
    cfg = load_env()
    kms = get_kms_client(cfg)

    ciphertext_blob = read_ciphertext_from_env_or_file()

    encryption_context = {"purpose": "wrap-data-key"}

    resp = kms.decrypt(
        CiphertextBlob=ciphertext_blob,
        EncryptionContext=encryption_context,
    )

    plaintext = resp["Plaintext"]

    print({
        "PlaintextLen": len(plaintext),
        "PlaintextB64": base64.b64encode(plaintext).decode("utf-8"),
        "KeyId": resp.get("KeyId"),
    })


if __name__ == "__main__":
    main()
