from fastapi import FastAPI
from pymongo import MongoClient
import boto3
import uuid
import json
from datetime import datetime

import config

app = FastAPI()

# MongoDB connection
mongo_client = MongoClient(config.MONGODB_URI)
db = mongo_client[config.MONGODB_DB]
orders_collection = db["orders"]

# SQS client
sqs = boto3.client(
    "sqs",
    region_name=config.AWS_REGION,
    endpoint_url=config.SQS_ENDPOINT,
    aws_access_key_id=config.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY
)

# Resolve queue URL
queue_url = sqs.get_queue_url(
    QueueName=config.ORDER_INITIATED_QUEUE
)["QueueUrl"]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/orders")
def create_order(order: dict):

    order_id = str(uuid.uuid4())

    order_data = {
        "_id": order_id,
        "customer_id": order["customer_id"],
        "items": order["items"],
        "total_amount": order["total_amount"],
        "status": "PENDING",
        "created_at": datetime.utcnow()
    }

    # Save order to MongoDB
    orders_collection.insert_one(order_data)

    # Create event
    event = {
        "event_type": "OrderInitiated",
        "order_id": order_id,
        "customer_id": order["customer_id"],
        "items": order["items"],
        "total_amount": order["total_amount"]
    }

    # Publish event to SQS
    sqs.send_message(
        QueueUrl=queue_url,
        MessageBody=json.dumps(event)
    )

    return {
        "order_id": order_id,
        "status": "PENDING"
    }


@app.get("/orders/{order_id}")
def get_order(order_id: str):

    order = orders_collection.find_one({"_id": order_id})

    if not order:
        return {"error": "Order not found"}

    order["_id"] = str(order["_id"])

    return order

@app.get("/orders/{order_id}")
def get_order_status(order_id: str):

    order = orders_collection.find_one({"order_id": order_id})

    if not order:
        return {"error": "Order not found"}

    return {
        "order_id": order["order_id"],
        "status": order["status"]
    }