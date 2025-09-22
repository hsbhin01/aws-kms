#!/usr/bin/env python3
import os
import sys
import base64

from dotenv import load_dotenv

# Ensure local imports work when executed directly
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from kms_util import get_kms_client, load_env, read_env_b64, write_file, write_b64  # noqa: E402


def main():
    load_dotenv()
    cfg = load_env()
    kms = get_kms_client(cfg)

    key_id = os.getenv("KMS_KEY_ID") or os.getenv("KMS_KEY_ALIAS")
    if not key_id:
        raise ValueError("Set KMS_KEY_ID or KMS_KEY_ALIAS in .env")

    plaintext_key = read_env_b64("DATA_KEY_PLAINTEXT_B64")

    encryption_context = {"purpose": "wrap-data-key"}

    resp = kms.encrypt(
        KeyId=key_id,
        Plaintext=plaintext_key,
        EncryptionContext=encryption_context,
    )

    ciphertext_blob = resp["CiphertextBlob"]

    out_bin = os.getenv("ENCRYPTED_DATAKEY_BIN", "encrypted_datakey.bin")
    out_b64 = os.getenv("ENCRYPTED_DATAKEY_B64", "encrypted_datakey.b64")

    write_file(out_bin, ciphertext_blob)
    write_b64(out_b64, ciphertext_blob)

    print({
        "KeyId": resp.get("KeyId"),
        "CiphertextBlobSize": len(ciphertext_blob),
        "OutBin": out_bin,
        "OutB64": out_b64,
        "CiphertextPreviewB64": base64.b64encode(ciphertext_blob)[:32].decode("utf-8") + "...",
    })


if __name__ == "__main__":
    main()
