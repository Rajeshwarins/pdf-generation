import os
import boto3
import base64
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv()

def get_header_logo_base64() -> str:
    endpoint = str(os.getenv("MINIO_ENDPOINT", "127.0.0.1:9000"))
    access_key = str(os.getenv("MINIO_ACCESS_KEY", ""))
    secret_key = str(os.getenv("MINIO_SECRET_KEY", ""))
    bucket_name = str(os.getenv("MINIO_BUCKET_NAME", "customer-logo"))

    if not endpoint.startswith("http"):
        endpoint = f"http://{endpoint}"

    try:
        s3_client = boto3.client(
            "s3",
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            endpoint_url=endpoint,
            config=Config(signature_version='s3v4', connect_timeout=5, read_timeout=5)
        )

        # 1. Dynamically list objects in the bucket
        response = s3_client.list_objects_v2(Bucket=bucket_name, MaxKeys=1)
        
        if 'Contents' not in response or len(response['Contents']) == 0:
            print(f"--- MINIO ERROR: No files found in bucket '{bucket_name}' ---")
            return ""

        # 2. Get the filename of the first file found
        file_name = response['Contents'][0]['Key']
        print(f"--- AUTO-FETCHED FILE: {file_name} ---")

        # 3. Download the bytes for that specific file
        obj_response = s3_client.get_object(Bucket=bucket_name, Key=file_name)
        image_bytes = obj_response['Body'].read()
        
        # 4. Convert to Base64
        encoded_string = base64.b64encode(image_bytes).decode('utf-8')
        ext = file_name.split('.')[-1].lower()
        mime_type = "image/jpeg" if ext in ["jpg", "jpeg"] else f"image/{ext}"
        
        return f"data:{mime_type};base64,{encoded_string}"

    except Exception as e:
        print(f"--- MINIO CRASHED: {str(e)} ---")
        return ""
    

    
# import os
# import boto3
# import base64
# from botocore.config import Config
# from dotenv import load_dotenv

# load_dotenv()

# def get_header_logo_base64(file_name: str) -> str:
#     if not file_name or "{{" in str(file_name):
#         return ""

#     endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
#     access_key = os.getenv("MINIO_ACCESS_KEY")
#     secret_key = os.getenv("MINIO_SECRET_KEY")
#     bucket_name = os.getenv("MINIO_BUCKET_NAME", "customer-logo")
#     secure = os.getenv("MINIO_SECURE", "false").lower() == "true"

#     if not endpoint.startswith("http"):
#         endpoint = ("https://" if secure else "http://") + endpoint

#     try:
#         s3_client = boto3.client(
#             "s3",
#             aws_access_key_id=access_key,
#             aws_secret_access_key=secret_key,
#             endpoint_url=endpoint,
#             config=Config(signature_version='s3v4', connect_timeout=5, read_timeout=5)
#         )

#         # Download bytes
#         response = s3_client.get_object(Bucket=bucket_name, Key=file_name)
#         image_data = response['Body'].read()

#         # Convert to Base64
#         base64_encoded = base64.b64encode(image_data).decode('utf-8')
        
#         # Determine Mime Type
#         ext = file_name.split('.')[-1].lower()
#         mime_type = "image/jpeg" if ext in ["jpg", "jpeg"] else f"image/{ext}"

#         print(f"--- SUCCESS: {file_name} converted to Base64 ---")
#         return f"data:{mime_type};base64,{base64_encoded}"

#     except Exception as e:
#         print(f"--- MINIO ERROR: {str(e)} ---")
#         return ""