"""Real S3 calls against Floci. Start it first: docker compose -f cloud/floci.yaml up -d --wait"""

import os
import uuid

import boto3
import httpx
import pytest
from botocore.exceptions import ClientError

from fde_lab.raw_store import share_link, upload_folder

# Never run these against a real account: they create and delete buckets.
LOCAL = "localhost" in os.getenv("AWS_ENDPOINT_URL", "")
pytestmark = pytest.mark.skipif(not LOCAL, reason="Floci only: source cloud/env.sh")


@pytest.fixture
def bucket():
    s3, name = boto3.client("s3"), f"test-{uuid.uuid4().hex[:12]}"
    s3.create_bucket(Bucket=name, CreateBucketConfiguration={"LocationConstraint": "ap-south-1"})
    yield name
    for obj in s3.list_objects_v2(Bucket=name).get("Contents", []):
        s3.delete_object(Bucket=name, Key=obj["Key"])
    s3.delete_bucket(Bucket=name)


def test_second_upload_sends_nothing(bucket, tmp_path):
    (tmp_path / "a.csv").write_text("id\n1\n")
    (tmp_path / "b.csv").write_text("id\n2\n")
    assert upload_folder(bucket, tmp_path, "orders") == (2, 0)
    assert upload_folder(bucket, tmp_path, "orders") == (0, 2)


def test_changed_file_is_sent_again(bucket, tmp_path):
    (tmp_path / "a.csv").write_text("id\n1\n")
    upload_folder(bucket, tmp_path, "orders")
    (tmp_path / "a.csv").write_text("id\n1\n2\n")
    assert upload_folder(bucket, tmp_path, "orders") == (1, 0)


def test_missing_bucket_is_an_error(tmp_path):
    (tmp_path / "a.csv").write_text("id\n")
    with pytest.raises(ClientError):
        upload_folder("no-such-bucket-" + uuid.uuid4().hex, tmp_path, "orders")


def test_share_link_works_without_a_login(bucket, tmp_path):
    (tmp_path / "a.csv").write_text("id\n1\n")
    upload_folder(bucket, tmp_path, "orders")
    assert httpx.get(share_link(bucket, "orders/a.csv")).text == "id\n1\n"
