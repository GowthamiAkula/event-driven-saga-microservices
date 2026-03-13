import os
from dotenv import load_dotenv

load_dotenv()

# MySQL configuration
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_USER = os.getenv("MYSQL_USER", "inventory_user")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "inventory_pass")
MYSQL_DB = os.getenv("MYSQL_DB", "inventory_db")

# AWS / LocalStack configuration
AWS_ENDPOINT = os.getenv("AWS_ENDPOINT", "http://localhost:4566")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# SQS queues
ORDER_INITIATED_QUEUE = os.getenv("ORDER_INITIATED_QUEUE", "order-initiated-queue")
INVENTORY_EVENTS_QUEUE = os.getenv("INVENTORY_EVENTS_QUEUE", "inventory-events-queue")
PAYMENT_EVENTS_QUEUE = os.getenv("PAYMENT_EVENTS_QUEUE", "payment-events-queue")