import uuid
import warnings
from io import BytesIO
from PIL import Image, UnidentifiedImageError
from flask import Blueprint, request, jsonify
from app.storage import get_s3_client, S3_BUCKET_NAME
from botocore.exceptions import ClientError

Image.MAX_IMAGE_PIXELS = 25_000_000

warnings.simplefilter(
    "error",
    Image.DecompressionBombWarning
)

images_bp = Blueprint('images', __name__)

# Maximum upload size: 5 MB
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000

# Supported image formats and their expected MIME types
ALLOWED_FORMATS = {
    'PNG': ('png', 'image/png'),
    'JPEG': ('jpg', 'image/jpeg'),
    'GIF': ('gif', 'image/gif'),
    'WEBP': ('webp', 'image/webp')
}


@images_bp.route('/images/upload', methods=['POST'])
def upload_image():

    # Check whether an image was included
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    image = request.files['image']

    if image.filename == '':
        return jsonify({'error': 'No image selected'}), 400

    # Read the uploaded file
    image_data = image.read()

    # Check file size
    if len(image_data) > MAX_FILE_SIZE:
        return jsonify({'error': 'Image must be 5 MB or smaller'}), 413

    # Check that the file is not empty
    if not image_data:
        return jsonify({'error': 'Image file is empty'}), 400

    try:
        # Verify actual image content
        with Image.open(BytesIO(image_data)) as img:
            image_format = img.format

            # Check image dimensions
            if img.width * img.height > MAX_IMAGE_PIXELS:
                return jsonify({
                    'error': 'Image dimensions are too large'
                }), 400

            # Verify the image can be decoded
            img.verify()

        if image_format not in ALLOWED_FORMATS:
            return jsonify({'error': 'Unsupported image format'}), 400

        extension, content_type = ALLOWED_FORMATS[image_format]

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ):
        return jsonify({
            'error': 'Invalid, corrupted, or excessively large image'
        }), 400

    # Create a unique filename
    object_key = f"uploads/{uuid.uuid4()}.{extension}"

    try:
        s3 = get_s3_client()

        s3.upload_fileobj(
            BytesIO(image_data),
            S3_BUCKET_NAME,
            object_key,
            ExtraArgs={
                'ContentType': content_type
            }
        )

        # Generate a temporary URL for displaying the image
        image_url = s3.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': S3_BUCKET_NAME,
                'Key': object_key
            },
            ExpiresIn=3600
        )

        return jsonify({
            'message': 'Image uploaded successfully',
            'image_key': object_key,
            'image_url': image_url
        }), 201

    except Exception:
        return jsonify({'error': 'Image upload failed'}), 500


    
@images_bp.route('/images/<path:image_key>', methods=['GET'])

def get_image(image_key):

    # Only allow image keys from our uploads folder
    if not image_key.startswith('uploads/'):
        return jsonify({'error': 'Invalid image key'}), 400

    try:
        s3 = get_s3_client()

        # Check whether the image exists in S3
        s3.head_object(
            Bucket=S3_BUCKET_NAME,
            Key=image_key
        )

        # Generate a temporary URL
        image_url = s3.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': S3_BUCKET_NAME,
                'Key': image_key
            },
            ExpiresIn=3600
        )

        return jsonify({
            'image_key': image_key,
            'image_url': image_url
        }), 200

    except ClientError as error:
        error_code = error.response['Error']['Code']

        if error_code in ['404', 'NoSuchKey', 'NotFound']:
            return jsonify({'error': 'Image not found'}), 404

        return jsonify({'error': 'Unable to retrieve image'}), 500

    except Exception:
        return jsonify({'error': 'Unable to retrieve image'}), 500
