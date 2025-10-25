# myapp/views.py
import os
import io
import boto3
from django.shortcuts import render
from django.conf import settings
from django.core.files.storage import FileSystemStorage, default_storage
from django.core.files.base import ContentFile
from PIL import Image
from . import image_filters




def upload_image(request):
    """Handle image upload, apply filter, and render results."""
    if request.method == 'POST' and request.FILES.get('image'):
        uploaded_image = request.FILES['image']
        selected_filter = request.POST.get('filter')

        # --- Save uploaded image locally (unchanged) ---
        fs = FileSystemStorage()
        filename = fs.save(uploaded_image.name, uploaded_image)
        uploaded_path = fs.path(filename)

        print("DEBUG: Uploaded filename =", filename)
        print("DEBUG: Uploaded path =", uploaded_path)

        # Open the image
        image = Image.open(uploaded_path)

        try:
            # Apply selected filter
            processed_image = image_filters.apply_filter(image, selected_filter)

            # Build processed filename
            name, ext = os.path.splitext(filename)
            processed_filename = f"{name}_processed{ext}"
            processed_path = os.path.join(settings.MEDIA_ROOT, processed_filename)

            print("DEBUG: Processed filename =", processed_filename)
            print("DEBUG: Processed path =", processed_path)

            # --- Save processed image locally (unchanged) ---
            processed_image.save(processed_path)

            # --- Save processed image to S3 directly via boto3 ---
            import boto3
            buffer = io.BytesIO()
            processed_image.save(buffer, format=image.format or "PNG")
            buffer.seek(0)

            s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION_NAME,
            )

            processed_name_s3 = f"processed/{processed_filename}"
            s3_client.put_object(
                Bucket=settings.AWS_STORAGE_BUCKET_NAME,
                Key=processed_name_s3,
                Body=buffer,
                ContentType=f"image/{image.format.lower() if image.format else 'png'}",
                #ACL='public-read'
            )

            processed_url_s3 = f"https://{settings.AWS_STORAGE_BUCKET_NAME}.s3.{settings.AWS_S3_REGION_NAME}.amazonaws.com/{processed_name_s3}"

            # Build local URLs for display
            uploaded_url = fs.url(filename)
            processed_url = fs.url(processed_filename)

            print("DEBUG: Uploaded URL =", uploaded_url)
            print("DEBUG: Processed URL (local) =", processed_url)
            print("DEBUG: Processed URL (S3) =", processed_url_s3)

            return render(request, 'display.html', {
                'uploaded_image_url': uploaded_url,           # local original
                'processed_image_url': processed_url,         # local processed
                'processed_image_url_s3': processed_url_s3,  # S3 processed
                'filter_used': selected_filter,
            })

        except Exception as e:
            print("DEBUG: Error while processing =", str(e))
            return render(request, 'upload.html', {
                'error': f"Error processing image: {str(e)}"
            })

    # GET request or no file uploaded
    return render(request, 'upload.html')

