"""Keep the raw files in S3. Run: uv run fde-upload freshcart-raw-sanket"""

import argparse
import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

import boto3
from botocore.exceptions import ClientError

from fde_lab import config

if TYPE_CHECKING:  # only for mypy, not needed when the program runs
    from mypy_boto3_s3 import S3Client


def _same(s3: "S3Client", bucket: str, key: str, body: bytes) -> bool:
    """Is exactly this file already there? (ETag = MD5 for small files uploaded in one piece)"""
    try:
        head = s3.head_object(Bucket=bucket, Key=key)
    except ClientError as err:
        if err.response["Error"]["Code"] == "404":
            return False
        raise  # no permission, no bucket access: don't hide it
    return head["ETag"].strip('"') == hashlib.md5(body, usedforsecurity=False).hexdigest()


def upload_folder(bucket: str, folder: Path, prefix: str) -> tuple[int, int]:
    """Upload every CSV of a folder. Returns (uploaded, already there)."""
    s3 = boto3.client("s3")  # finds the login and the address by itself
    new = old = 0
    for path in sorted(folder.glob("*.csv")):
        key, body = f"{prefix}/{path.name}", path.read_bytes()
        if _same(s3, bucket, key, body):
            old += 1
        else:
            s3.put_object(Bucket=bucket, Key=key, Body=body)
            new += 1
    return new, old


def share_link(bucket: str, key: str, seconds: int = 600) -> str:
    """A link that works for a short time, without an AWS login."""
    params = {"Bucket": bucket, "Key": key}
    return boto3.client("s3").generate_presigned_url("get_object", Params=params, ExpiresIn=seconds)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bucket")
    args = parser.parse_args()
    folder = Path(config.DATA_DIR) / "orders"
    new, old = upload_folder(args.bucket, folder, "orders")
    if new + old == 0:
        raise SystemExit(f"no CSV files in {folder}")
    print(f"uploaded={new} already there={old}")
