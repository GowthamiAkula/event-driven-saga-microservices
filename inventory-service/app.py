import json
import boto3
import pymysql
import config
from flask import Flask
import threading

# MySQL connection
connection = pymysql.connect(
    host=config.MYSQL_HOST,
    user=config.MYSQL_USER,
    password=config.MYSQL_PASSWORD,
    database=config.MYSQL_DB
)

# SQS client
sqs = boto3.client(
    "sqs",
    endpoint_url=config.AWS_ENDPOINT,
    region_name=config.AWS_REGION,
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

# Order queue
order_queue = sqs.get_queue_url(
    QueueName=config.ORDER_INITIATED_QUEUE
)["QueueUrl"]

# Inventory events queue
inventory_queue = sqs.get_queue_url(
    QueueName=config.INVENTORY_EVENTS_QUEUE
)["QueueUrl"]

print("Inventory service listening for events...")

def consume_events():
    while True:

        messages = sqs.receive_message(
            QueueUrl=order_queue,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=5
        )

        if "Messages" not in messages:
            continue

        message = messages["Messages"][0]
        body = json.loads(message["Body"])

        print("Received event:", body)

        product = body["items"][0]["product_id"]
        quantity = body["items"][0]["quantity"]

        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT stock FROM inventory WHERE product_id=%s",
                (product,)
            )

            result = cursor.fetchone()

            if body["event_type"] == "OrderInitiated":

                if result and result[0] >= quantity:

                    new_stock = result[0] - quantity

                    cursor.execute(
                        "UPDATE inventory SET stock=%s WHERE product_id=%s",
                        (new_stock, product)
                    )

                    connection.commit()

                    print("Inventory reserved")

                    event = {
                        "event_type": "InventoryReserved",
                        "order_id": body["order_id"],
                        "items": body["items"]
                    }

                    sqs.send_message(
                        QueueUrl=inventory_queue,
                        MessageBody=json.dumps(event)
                    )

                    print("InventoryReserved event published")

            elif body["event_type"] == "InventoryRestore":

                new_stock = result[0] + quantity

                cursor.execute(
                    "UPDATE inventory SET stock=%s WHERE product_id=%s",
                    (new_stock, product)
                )

                connection.commit()

                print("Inventory restored due to payment failure")

        sqs.delete_message(
            QueueUrl=order_queue,
            ReceiptHandle=message["ReceiptHandle"]
        )

# Start consumer thread
threading.Thread(target=consume_events, daemon=True).start()


# Health endpoint
health_app = Flask(__name__)

@health_app.route("/health")
def health():
    return {"status": "inventory-service healthy"}, 200

health_app.run(port=5001)