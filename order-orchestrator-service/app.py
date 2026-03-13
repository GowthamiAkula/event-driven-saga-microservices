import json
import boto3
import config
from pymongo import MongoClient
from flask import Flask
import threading

# Idempotency protection
processed_events = set()

# Mongo connection
client = MongoClient("mongodb://admin:password@localhost:27017/?authSource=admin")
db = client["orders_db"]
orders_collection = db["orders"]

# SQS client
sqs = boto3.client(
    "sqs",
    endpoint_url=config.AWS_ENDPOINT,
    region_name=config.AWS_REGION,
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

queue_url = sqs.get_queue_url(
    QueueName=config.PAYMENT_EVENTS_QUEUE
)["QueueUrl"]

order_queue = sqs.get_queue_url(
    QueueName=config.ORDER_INITIATED_QUEUE
)["QueueUrl"]

print("Orchestrator listening for payment events...")

def consume_events():

    while True:

        messages = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=5
        )

        if "Messages" not in messages:
            continue

        message = messages["Messages"][0]
        body = json.loads(message["Body"])

        print("Received event:", body)

        event_key = body["event_type"] + "_" + body["order_id"]

        if event_key in processed_events:
            print("Duplicate orchestrator event ignored")
            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=message["ReceiptHandle"]
            )
            continue

        processed_events.add(event_key)

        order_id = body["order_id"]

        if body["event_type"] == "PaymentProcessed":

            orders_collection.update_one(
                {"order_id": order_id},
                {"$set": {"status": "COMPLETED"}}
            )

            print("Order marked as COMPLETED")

        elif body["event_type"] == "PaymentFailed":

            orders_collection.update_one(
                {"order_id": order_id},
                {"$set": {"status": "FAILED"}}
            )

            print("Order marked as FAILED")

            restore_event = {
                "event_type": "InventoryRestore",
                "order_id": order_id,
                "items": body["items"]
            }

            sqs.send_message(
                QueueUrl=order_queue,
                MessageBody=json.dumps(restore_event)
            )

            print("InventoryRestore event published")

        sqs.delete_message(
            QueueUrl=queue_url,
            ReceiptHandle=message["ReceiptHandle"]
        )

threading.Thread(target=consume_events, daemon=True).start()


# Health endpoint
health_app = Flask(__name__)

@health_app.route("/health")
def health():
    return {"status": "orchestrator healthy"}, 200

health_app.run(port=5003)