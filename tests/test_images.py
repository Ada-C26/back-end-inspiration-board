import io
from unittest.mock import MagicMock
import pytest
from PIL import Image
from app import create_app


@pytest.fixture
def client(monkeypatch):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    # Mock S3 so tests do not upload real files to AWS
    mock_s3 = MagicMock()

    mock_s3.generate_presigned_url.return_value = (
    "https://example.com/presigned-image"
)

    monkeypatch.setattr(
        "app.images.get_s3_client",
        lambda: mock_s3
    )

    with app.test_client() as client:
        yield client, mock_s3


def create_test_image(image_format="PNG"):
    image = Image.new("RGB", (100, 100), color="red")

    image_bytes = io.BytesIO()
    image.save(image_bytes, format=image_format)
    image_bytes.seek(0)

    return image_bytes


def test_upload_valid_png(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                create_test_image("PNG"),
                "test.png"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 201
    assert response.json["message"] == "Image uploaded successfully"
    assert response.json["image_key"].startswith("uploads/")
    assert response.json["image_url"]

    mock_s3.upload_fileobj.assert_called_once()


def test_upload_without_image(client):
    test_client, mock_s3 = client

    response = test_client.post("/api/images/upload")

    assert response.status_code == 400
    assert response.json["error"] == "No image file provided"

    mock_s3.upload_fileobj.assert_not_called()


def test_upload_empty_file(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (io.BytesIO(b""), "empty.png")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert response.json["error"] == "Image file is empty"

    mock_s3.upload_fileobj.assert_not_called()


def test_upload_invalid_image(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                io.BytesIO(b"This is not an image"),
                "fake.png"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400

    mock_s3.upload_fileobj.assert_not_called()


def test_upload_unsupported_image_format(client):
    test_client, mock_s3 = client

    bmp_image = create_test_image("BMP")

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (bmp_image, "test.bmp")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400

    mock_s3.upload_fileobj.assert_not_called()


def test_upload_image_over_5mb(client):
    test_client, mock_s3 = client

    large_file = io.BytesIO(b"x" * (5 * 1024 * 1024 + 1))

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (large_file, "large.png")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 413

    mock_s3.upload_fileobj.assert_not_called()



def test_upload_valid_jpeg(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                create_test_image("JPEG"),
                "test.jpg"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 201
    assert response.json["image_key"].endswith(".jpg")


def test_upload_valid_webp(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                create_test_image("WEBP"),
                "test.webp"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 201
    assert response.json["image_key"].endswith(".webp")


def test_upload_empty_filename(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                create_test_image("PNG"),
                ""
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert response.json["error"] == "No image selected"


def test_s3_upload_failure(client):
    test_client, mock_s3 = client

    mock_s3.upload_fileobj.side_effect = Exception("S3 error")

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                create_test_image("PNG"),
                "test.png"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 500
    assert response.json["error"] == "Image upload failed"


def test_upload_uses_correct_content_type(client):
    test_client, mock_s3 = client

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (
                create_test_image("PNG"),
                "test.png"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 201

    upload_args = mock_s3.upload_fileobj.call_args

    assert upload_args.kwargs["ExtraArgs"]["ContentType"] == "image/png"

def test_retrieve_image(client):
    test_client, mock_s3 = client

    response = test_client.get(
        "/api/images/uploads/test-image.jpeg"
    )

    assert response.status_code == 200
    assert response.json["image_key"] == "uploads/test-image.jpeg"
    assert response.json["image_url"] == "https://example.com/presigned-image"


def test_retrieve_image_invalid_key(client):
    test_client, mock_s3 = client

    response = test_client.get(
        "/api/images/invalid/test-image.jpeg"
    )

    assert response.status_code == 400
    assert response.json["error"] == "Invalid image key"


def test_retrieve_image_not_found(client):
    from botocore.exceptions import ClientError

    test_client, mock_s3 = client

    mock_s3.head_object.side_effect = ClientError(
        {
            'Error': {
                'Code': '404',
                'Message': 'Not Found'
            }
        },
        'HeadObject'
    )

    response = test_client.get(
        "/api/images/uploads/missing-image.jpeg"
    )

    assert response.status_code == 404
    assert response.json["error"] == "Image not found"


def test_retrieve_image_s3_error(client):
    from botocore.exceptions import ClientError

    test_client, mock_s3 = client

    mock_s3.head_object.side_effect = ClientError(
        {
            'Error': {
                'Code': 'AccessDenied',
                'Message': 'Access Denied'
            }
        },
        'HeadObject'
    )

    response = test_client.get(
        "/api/images/uploads/test-image.jpeg"
    )

    assert response.status_code == 500
    assert response.json["error"] == "Unable to retrieve image"



def test_request_exceeds_maximum_size(client):
    test_client, mock_s3 = client

    large_file = io.BytesIO(b"x" * (7 * 1024 * 1024))

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (large_file, "large-image.jpg")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 413
    assert response.json["error"] == (
        "Request is too large. Maximum upload size is 5 MB."
    )

    mock_s3.upload_fileobj.assert_not_called()


def test_upload_image_exceeds_pixel_limit(client):
    test_client, mock_s3 = client

    # Create an image slightly larger than 25 million pixels
    large_image = Image.new(
        "RGB",
        (5001, 5000),
        color="red"
    )

    image_bytes = io.BytesIO()
    large_image.save(image_bytes, format="PNG")
    image_bytes.seek(0)

    response = test_client.post(
        "/api/images/upload",
        data={
            "image": (image_bytes, "large-dimensions.png")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert response.json["error"] == "Image dimensions are too large"

    # Confirm the image was never uploaded to S3
    mock_s3.upload_fileobj.assert_not_called()

