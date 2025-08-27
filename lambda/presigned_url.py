import boto3
import json
import time
import os

s3 = boto3.client('s3')
UPLOAD_BUCKET = "manara-image-upload"
PROCESSED_BUCKET = "manara-image-processed"

def lambda_handler(event, context):
    # unique filename based on timestamp
    file_name = f"upload-{int(time.time())}.jpg"
    
    # generate presigned URL for PUT (upload)
    upload_url = s3.generate_presigned_url(
        'put_object',
        Params={'Bucket': UPLOAD_BUCKET, 'Key': file_name},
        ExpiresIn=300  # valid for 5 minutes
    )
    
    # processed file will be saved by ImageProcessor Lambda as bw-<filename>
    processed_file = f"bw-{file_name}"
    processed_url = f"https://{PROCESSED_BUCKET}.s3.amazonaws.com/{processed_file}"
    
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "upload_url": upload_url,
            "file_name": file_name,
            "processed_url": processed_url
        })
    }
