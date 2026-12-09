
import os
import boto3


AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

S3_BUCKET_NAME = os.getenv(
    "S3_BUCKET_NAME",
    "inspiration-board-images-simran-team-2026"
)


def get_s3_client():
    """Create and return an AWS S3 client."""

    return boto3.client(
        "s3",
        region_name=AWS_REGION
    )
