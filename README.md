# AWS Serverless Image Processing

## Project Overview

This project demonstrates a **serverless image processing pipeline** built on AWS.  
Users upload an image through a simple web interface hosted on Amazon S3. The application then uses a combination of AWS services to process the image and deliver a black & white version back to the user.  

The pipeline is fully event-driven:  
- Uploaded images are stored in an **S3 upload bucket**.  
- An **Image Processor Lambda function** automatically triggers, converts the image to black & white using Pillow, and stores the result in a **processed images S3 bucket**.  
- The Lambda also writes **metadata** (filename, timestamp, processed URL, status) into **DynamoDB**.  
- A **Presigned URL Lambda function**, exposed via **API Gateway**, provides secure temporary upload links so users can upload without AWS credentials.  
- **CloudWatch** logs are used to monitor and debug the Lambda functions.  

This project showcases:  
- Serverless architecture design  
- Event-driven workflows (S3 → Lambda → S3 + DynamoDB)  
- Using presigned URLs for secure uploads  
- Logging and monitoring with CloudWatch  
- Deploying a simple static frontend on S3  

**Live Demo URL:**  
👉 [http://manara-frontend.s3-website.eu-west-3.amazonaws.com](http://manara-frontend.s3-website.eu-west-3.amazonaws.com)

## 2. Architecture Diagram

The solution follows a **serverless, event-driven architecture** on AWS:

![Architecture Diagram](./architecture/architecture-diagram.png)

1. The **user** opens a static website hosted in **Amazon S3 (Frontend Website)**.  
2. When the user selects a file and clicks **Upload**, the frontend calls **API Gateway**.  
3. API Gateway invokes the **Presigned URL Lambda**, which returns:  
   - A **presigned PUT URL** for uploading the image to the S3 upload bucket.  
   - The expected URL of the processed image (to be shown later).  
4. The user’s browser uploads the image directly to the **S3 Upload Bucket** using the presigned URL.  
5. The **S3 Upload Bucket** generates an **event notification** which triggers the **Image Processor Lambda**.  
6. The **Image Processor Lambda**:  
   - Downloads the image from the upload bucket.  
   - Converts it to black & white using Pillow.  
   - Saves the processed image in the **S3 Processed Bucket**.  
   - Stores metadata in **DynamoDB**, including filename, upload timestamp, processed URL, and status.  
7. Both Lambdas send execution logs to **CloudWatch** for monitoring and debugging.

## 3. AWS Services Used

- **Amazon S3**  
  - Stores original uploaded images (`manara-image-upload`).  
  - Stores processed images (`manara-image-processed`).  
  - Hosts the static frontend website (`manara-frontend`).  

- **AWS Lambda**  
  - **Image Processor Lambda**: triggered by S3 upload events, processes images (B&W conversion), and writes metadata to DynamoDB.  
  - **Presigned URL Lambda**: generates temporary presigned URLs for secure uploads without exposing AWS credentials.  

- **Amazon API Gateway**  
  - Provides a public HTTP endpoint for the frontend to request presigned URLs.  

- **Amazon DynamoDB**  
  - Stores metadata records for each processed image:  
    - `file_name`  
    - `upload_time`  
    - `processed_url`  
    - `status`  

- **Amazon CloudWatch**  
  - Captures logs from both Lambda functions for monitoring, debugging, and error analysis.  

- **AWS IAM**  
  - Provides secure roles and policies for Lambda to access S3 and DynamoDB.  

## 4. Setup Instructions

Follow these steps to recreate the project:

### 1.Create S3 Buckets
- Create two buckets: one for uploads and one for processed images.
- Enable static website hosting on a third bucket for the frontend.
- ![S3 Buckets](./screenshots/s3/s3-buckets.png)
- ![S3 Static Hosting](./screenshots/s3/s3-hosting.png)

### 2.Create the Image Processor Lambda
- Use Python 3.9 runtime.
- Add a Lambda Layer containing the Pillow library.
- Upload the function code (`lambda/image_processor.py`).
- Attach IAM role with S3 + DynamoDB permissions.
- Configure S3 event trigger for the upload bucket.
- ![Image Processor Lambda](./screenshots/lambda/image-processor-function.png)
- ![Image Processor Permissions](./screenshots/iam/image-processor-permissions.png)

### 3.Create DynamoDB Table
- Table name: `ImageProcessingMetadata`
- Partition key: `file_name` (String)
- ![DynamoDB Table](./screenshots/dynamodb/metadata-table.png)
- ![DynamoDB Items](./screenshots/dynamodb/table-items.png)

### 4.Create the Presigned URL Lambda
- Use Python 3.9 runtime.
- Upload the function code (`lambda/presigned_url.py`).
- Attach IAM role with S3 permissions.
- ![Presigned URL Lambda](./screenshots/lambda/presigned-url-function.png)
- ![Presigned URL Permissions](./screenshots/iam/presigned-url-permissions.png)

### 5.Create API Gateway
- Create an HTTP API.
- Integrate it with the Presigned URL Lambda.
- Deploy and copy the invoke URL.
- ![API Gateway Integration](./screenshots/api-gateway/api-integration.png)
- ![API Gateway Endpoint](./screenshots/api-gateway/api-endpoint.png)

### 6.Deploy the Frontend
- Upload `frontend/index.html` to the static hosting bucket.
- Update the JavaScript with your API Gateway URL.
- Access the application via the S3 website endpoint.

### 7.Monitoring with CloudWatch
- Lambda execution logs are stored in CloudWatch.
- Useful for debugging upload events and image processing.
- ![Image Processor Logs](./screenshots/cloudwatch/image-processor-logs.png)
- ![Presigned URL Logs](./screenshots/cloudwatch/presigned-url-logs.png)

## 5. Demo

The application is deployed and accessible through the following link:

👉 **Live URL:** [http://manara-frontend.s3-website.eu-west-3.amazonaws.com](http://manara-frontend.s3-website.eu-west-3.amazonaws.com)

### Example Run
1. Open the web interface.  
   ![Frontend Upload Page](./frontend/website-page.png)  

2. Select an image and click **Upload**.  
3. Wait a few seconds while the image is processed.  
4. A link to the processed (black & white) image appears.  
   ![Frontend Processed Page](./frontend/website-page-processed.png)  

### Video Demo
🎥 [Watch the video demo here](./demo/demo-video.webm)  

## Future Improvements

- Add **authentication with Amazon Cognito** to restrict uploads to registered users.  
- Use **AWS Step Functions** to orchestrate multiple processing steps (resize + watermark + grayscale).  
- Integrate **Amazon CloudFront + HTTPS** for faster and secure global delivery.  
- Optimize **IAM policies** for least privilege.  