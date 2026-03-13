import os
from dotenv import load_dotenv

load_dotenv()

# AWS configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ENDPOINT = os.getenv("AWS_ENDPOINT", "http://localhost:4566")

# SQS queues
INVENTORY_EVENTS_QUEUE = os.getenv("INVENTORY_EVENTS_QUEUE", "inventory-events-queue")
PAYMENT_EVENTS_QUEUE = os.getenv("PAYMENT_EVENTS_QUEUE", "payment-events-queue")