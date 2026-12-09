
import uuid
from flask import Blueprint, request, jsonify
from app.storage import get_s3_client, S3_BUCKET_NAME

images_bp = Blueprint('images', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'avif'}

@images_bp.route('/images/upload', methods=['POST'])
def upload_image():
    # Check whether an image was included in the request
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    image = request.files['image']

    if image.filename == '':
        return jsonify({'error': 'No image selected'}), 400

    # Check the file extension
    extension = image.filename.rsplit('.', 1)[-1].lower()

    if '.' not in image.filename or extension not in ALLOWED_EXTENSIONS:
        return jsonify({'error': 'Unsupported image format'}), 400

    # Create a unique filename to avoid overwriting existing images
    object_key = f"uploads/{uuid.uuid4()}.{extension}"

    try:
        s3 = get_s3_client()

        s3.upload_fileobj(
            image,
            S3_BUCKET_NAME,
            object_key,
            ExtraArgs={
                'ContentType': image.mimetype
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
