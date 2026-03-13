import os
from dotenv import load_dotenv

load_dotenv()

# AWS configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "test")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "test")

# LocalStack endpoint
SQS_ENDPOINT = os.getenv("SQS_ENDPOINT", "http://localhost:4566")

# SQS queue
ORDER_INITIATED_QUEUE = os.getenv("ORDER_INITIATED_QUEUE", "order-initiated-queue")

# MongoDB configuration
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://admin:password@localhost:27017/?authSource=admin"
)

MONGODB_DB = os.getenv("MONGODB_DB", "orders_db")