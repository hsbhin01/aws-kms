#!/usr/bin/env python3
import os
import sys
from typing import Optional

from dotenv import load_dotenv

# Ensure local imports work when executed directly
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from kms_util import get_kms_client, load_env  # noqa: E402


def ensure_alias(kms, key_id: str, alias_name: Optional[str]) -> None:
    if not alias_name:
        return
    if not alias_name.startswith("alias/"):
        alias_name = f"alias/{alias_name}"

    # Check if alias exists
    paginator = kms.get_paginator("list_aliases")
    for page in paginator.paginate():
        for alias in page.get("Aliases", []):
            if alias.get("AliasName") == alias_name:
                # Update alias if points to another key
                target = alias.get("TargetKeyId")
                if target != key_id and target is not None:
                    kms.update_alias(AliasName=alias_name, TargetKeyId=key_id)
                return

    kms.create_alias(AliasName=alias_name, TargetKeyId=key_id)


def main():
    load_dotenv()
    cfg = load_env()
    kms = get_kms_client(cfg)

    description = os.getenv("KMS_KEY_DESCRIPTION", "Customer managed symmetric key for data key wrapping")
    alias_name = os.getenv("KMS_KEY_ALIAS", "")

    resp = kms.create_key(
        Description=description,
        KeyUsage="ENCRYPT_DECRYPT",
        KeySpec="SYMMETRIC_DEFAULT",
        Origin="AWS_KMS",
        MultiRegion=False,
        Tags=[{"TagKey": "Project", "TagValue": "aws-kms-playground"}],
    )

    key_md = resp["KeyMetadata"]
    key_id = key_md["KeyId"]
    arn = key_md["Arn"]

    if alias_name:
        ensure_alias(kms, key_id, alias_name)

    print({"KeyId": key_id, "Arn": arn, "Alias": alias_name or None})


if __name__ == "__main__":
    main()
