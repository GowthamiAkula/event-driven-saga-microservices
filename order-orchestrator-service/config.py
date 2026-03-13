import os
from dotenv import load_dotenv

load_dotenv()

# AWS configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ENDPOINT = os.getenv("AWS_ENDPOINT", "http://localhost:4566")

# MongoDB configuration
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://admin:password@localhost:27017/?authSource=admin"
)

MONGO_DB = os.getenv("MONGO_DB", "orders_db")

# SQS queues
PAYMENT_EVENTS_QUEUE = os.getenv("PAYMENT_EVENTS_QUEUE", "payment-events-queue")
ORDER_INITIATED_QUEUE = os.getenv("ORDER_INITIATED_QUEUE", "order-initiated-queue")