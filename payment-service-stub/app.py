import json
import time
import random
import boto3
import config
from flask import Flask
import threading
# Track processed payments (Idempotency)
processed_payments = set()

# SQS client
sqs = boto3.client(
    "sqs",
    endpoint_url=config.AWS_ENDPOINT,
    region_name=config.AWS_REGION,
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

# Get queue URLs
inventory_queue = sqs.get_queue_url(
    QueueName=config.INVENTORY_EVENTS_QUEUE
)["QueueUrl"]

payment_queue = sqs.get_queue_url(
    QueueName=config.PAYMENT_EVENTS_QUEUE
)["QueueUrl"]

print("Payment service listening for events...")

while True:

    messages = sqs.receive_message(
        QueueUrl=inventory_queue,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=5
    )

    if "Messages" not in messages:
        continue

    message = messages["Messages"][0]
    body = json.loads(message["Body"])

    print("Received event:", body)

    order_id = body["order_id"]

    # Idempotency check
    if order_id in processed_payments:
        print("Duplicate payment event ignored")
        sqs.delete_message(
            QueueUrl=inventory_queue,
            ReceiptHandle=message["ReceiptHandle"]
        )
        continue

    processed_payments.add(order_id)

    if body["event_type"] == "InventoryReserved":

        print("Processing payment...")
        time.sleep(2)

        if random.random() < 0.3:

            event = {
                "event_type": "PaymentFailed",
                "order_id": order_id,
                "items": body["items"]
            }

            print("Payment FAILED")

        else:

            event = {
                "event_type": "PaymentProcessed",
                "order_id": order_id,
                "items": body["items"]
            }

            print("Payment SUCCESS")

        sqs.send_message(
            QueueUrl=payment_queue,
            MessageBody=json.dumps(event)
        )

        print("Payment event published")

    sqs.delete_message(
        QueueUrl=inventory_queue,
        ReceiptHandle=message["ReceiptHandle"]
    )

health_app = Flask(__name__)

@health_app.route("/health")
def health():
    return {"status": "inventory-service healthy"}, 200

def start_health_server():
    health_app.run(port=5001)

threading.Thread(target=start_health_server, daemon=True).start()