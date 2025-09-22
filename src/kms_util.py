import os
import base64
from dataclasses import dataclass
from typing import Optional

import boto3
from botocore.config import Config
from dotenv import load_dotenv


@dataclass
class AwsConfig:
    access_key_id: str
    secret_access_key: str
    region: str


def load_env() -> AwsConfig:
    load_dotenv()
    access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
    secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    region = os.getenv("AWS_REGION", "ap-northeast-2")

    if not access_key_id or not secret_access_key:
        raise ValueError("AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY must be set in .env")

    return AwsConfig(access_key_id=access_key_id, secret_access_key=secret_access_key, region=region)


def get_kms_client(config: Optional[AwsConfig] = None):
    if config is None:
        config = load_env()

    session = boto3.session.Session(
        aws_access_key_id=config.access_key_id,
        aws_secret_access_key=config.secret_access_key,
        region_name=config.region,
    )

    return session.client(
        "kms",
        config=Config(
            retries={"max_attempts": 5, "mode": "standard"},
            user_agent_extra="aws-kms-playground/1.0",
        ),
    )


def read_env_b64(name: str) -> bytes:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required env var: {name}")
    try:
        return base64.b64decode(value, validate=True)
    except Exception as exc:
        raise ValueError(f"Env var {name} must be base64. {exc}") from exc


def write_file(path: str, data: bytes) -> None:
    with open(path, "wb") as f:
        f.write(data)


def write_b64(path: str, data: bytes) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(base64.b64encode(data).decode("utf-8"))
