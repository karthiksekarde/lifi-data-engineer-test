import boto3
from botocore.client import Config
import os

# quick script to get data into minio for testing

def get_s3():
    # connect to minio (s3 compatible)
    return boto3.client(
        's3',
        endpoint_url="http://localhost:9000",
        aws_access_key_id="minioadmin",
        aws_secret_access_key="minioadmin",
        config=Config(signature_version='s3v4'),
        region_name='us-east-1'  # doesn't matter for minio
    )

def setup_bucket(s3, bucket="fastcommerce-data"):
    # create bucket if needed
    try:
        s3.head_bucket(Bucket=bucket)
        print(f"bucket {bucket} exists")
    except:
        try:
            s3.create_bucket(Bucket=bucket)
            print(f"created bucket {bucket}")
        except Exception as e:
            print(f"failed to create bucket: {e}")

def upload_files():
    s3 = get_s3()
    bucket = "fastcommerce-data"
    
    setup_bucket(s3, bucket)
    
    # upload product catalog
    products_file = "../Evaluation-Files/product_catalog.json"
    if os.path.exists(products_file):
        s3.upload_file(products_file, bucket, "raw/product_catalog/product_catalog.json")
        print("uploaded products")
    else:
        print("products file missing")
    
    # upload inventory data  
    inventory_file = "../Evaluation-Files/inventory_updates.csv"
    if os.path.exists(inventory_file):
        s3.upload_file(inventory_file, bucket, "raw/inventory/inventory_updates.csv")
        print("uploaded inventory")
    else:
        print("inventory file missing")
    

if __name__ == "__main__":
    print("uploading test data to minio...")
    upload_files()
    print("done")