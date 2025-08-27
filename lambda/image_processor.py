import boto3
from PIL import Image
import os
from datetime import datetime

# AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

# DynamoDB table name
TABLE_NAME = "ImageProcessingMetadata"
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    # Get bucket and file details
    source_bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    target_bucket = "manara-image-processed"
    
    # Paths inside Lambda
    download_path = f"/tmp/{os.path.basename(key)}"
    processed_key = f"bw-{os.path.basename(key)}"
    upload_path = f"/tmp/{processed_key}"

    # Download file from S3
    s3.download_file(source_bucket, key, download_path)

    # Open and convert to grayscale (black & white)
    with Image.open(download_path) as img:
        bw_img = img.convert("L")   # "L" mode = grayscale
        bw_img.save(upload_path)

    # Upload back to processed bucket
    s3.upload_file(upload_path, target_bucket, processed_key)

    # Construct processed image URL
    processed_url = f"https://{target_bucket}.s3.amazonaws.com/{processed_key}"

    # Save metadata in DynamoDB
    table.put_item(
        Item={
            'file_name': processed_key,
            'upload_time': datetime.utcnow().isoformat(),
            'processed_url': processed_url,
            'status': 'processed'
        }
    )

    return {
        'status': 'success',
        'source': f"{source_bucket}/{key}",
        'destination': f"{target_bucket}/{processed_key}",
    }
