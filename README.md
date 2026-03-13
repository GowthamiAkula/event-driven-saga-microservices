# Event-Driven Order Processing System using SQS Saga Pattern

## Project Overview

This project implements a **production-style event-driven microservices architecture** using the **Saga orchestration pattern** to handle distributed transactions.

The system simulates a real-world **e-commerce order processing pipeline** where multiple services collaborate asynchronously using **Amazon SQS (via LocalStack)**.

The architecture ensures **fault tolerance, eventual consistency, and rollback capability** through Saga compensation logic.

This design is similar to patterns used by companies such as **Uber, Netflix, and Amazon** for distributed transaction management.

---

# Architecture

The system consists of four independent microservices communicating through **SQS event queues**.

```
Client
   │
   ▼
Order API Service
   │
   ▼
order-initiated-queue
   │
   ▼
Inventory Service
   │
   ▼
inventory-events-queue
   │
   ▼
Payment Service
   │
   ▼
payment-events-queue
   │
   ▼
Order Orchestrator Service
```

### Compensation Flow (Saga Rollback)

If payment fails:

```
PaymentFailed
   │
   ▼
Order marked FAILED
   │
   ▼
InventoryRestore event
   │
   ▼
Inventory stock restored
```

This guarantees **system consistency even when failures occur**.

---

# Microservices

## 1️⃣ Order API Service

Responsibilities:

* Accepts new order requests
* Stores order in MongoDB
* Publishes **OrderInitiated** event
* Provides order status API

Endpoints:

```
POST /orders
GET /orders/{order_id}
GET /health
```

---

## 2️⃣ Inventory Service

Responsibilities:

* Consumes **OrderInitiated** events
* Checks product stock in MySQL
* Reserves inventory
* Publishes **InventoryReserved**
* Handles **InventoryRestore** for rollback

Health Endpoint:

```
GET /health
```

---

## 3️⃣ Payment Service (Stub)

Responsibilities:

* Consumes **InventoryReserved**
* Simulates payment processing
* Randomly produces:

```
PaymentProcessed
PaymentFailed
```

Health Endpoint:

```
GET /health
```

---

## 4️⃣ Order Orchestrator Service

Responsibilities:

* Listens to payment events
* Updates order status in MongoDB
* Handles Saga compensation
* Triggers **InventoryRestore** if payment fails

Health Endpoint:

```
GET /health
```

---

# Technologies Used

| Component            | Technology |
| -------------------- | ---------- |
| API Framework        | FastAPI    |
| Background Services  | Python     |
| Messaging            | Amazon SQS |
| Local AWS Simulation | LocalStack |
| Database             | MongoDB    |
| Inventory Storage    | MySQL      |
| Containerization     | Docker     |
| Testing              | PyTest     |
| Health Monitoring    | Flask      |

---

# Message Queues

| Queue                  | Purpose           |
| ---------------------- | ----------------- |
| order-initiated-queue  | Order events      |
| inventory-events-queue | Inventory results |
| payment-events-queue   | Payment outcomes  |

Dead Letter Queues:

```
order-initiated-dlq
inventory-events-dlq
payment-events-dlq
```

DLQs store messages that fail repeatedly.

---

# Idempotency Protection

Consumers include **duplicate event protection**:

```
processed_events = set()
```

Duplicate SQS deliveries are ignored safely.

This prevents:

* double inventory deduction
* double order completion
* duplicate payment processing

---

# Project Folder Structure

```
my-event-driven-app
│
├── order-api-service
│   ├── app.py
│   ├── config.py
│
├── inventory-service
│   ├── app.py
│   ├── config.py
│
├── payment-service-stub
│   ├── app.py
│   ├── config.py
│
├── order-orchestrator-service
│   ├── app.py
│   ├── config.py
│
├── tests
│   ├── test_inventory.py
│   ├── test_payment.py
│   ├── test_orchestrator.py
│
├── docker-compose.yml
└── README.md
```

---

# Running the Project

## 1️⃣ Start Infrastructure

```
docker compose up -d
```

This launches:

* MongoDB
* MySQL
* LocalStack (AWS services)

---

## 2️⃣ Create Required SQS Queues

```
aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name order-initiated-queue
aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name inventory-events-queue
aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name payment-events-queue

aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name order-initiated-dlq
aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name inventory-events-dlq
aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name payment-events-dlq
```

Verify:

```
aws --endpoint-url=http://localhost:4566 sqs list-queues
```

---

## 3️⃣ Start Services

Open **four terminals**.

### Terminal 1 — Order API

```
cd order-api-service
python -m uvicorn app:app --reload --port 8000
```

### Terminal 2 — Inventory Service

```
cd inventory-service
python app.py
```

### Terminal 3 — Payment Service

```
cd payment-service-stub
python app.py
```

### Terminal 4 — Orchestrator

```
cd order-orchestrator-service
python app.py
```

---

# Testing the System

Create an order:

```
curl -X POST http://localhost:8000/orders \
-H "Content-Type: application/json" \
-d '{*+58
"customer_id":"cust123",
"items":[{"product_id":"p1","quantity":1}],
"total_amount":100
}'
```

Response:

```
{
 "order_id": "UUID",
 "status": "PENDING"
}
```

---

# Example Event Flow

### Successful Order

```
OrderInitiated
InventoryReserved
PaymentProcessed
Order COMPLETED
```

### Failed Payment

```
OrderInitiated
InventoryReserved
PaymentFailed
Order FAILED
InventoryRestore
```

---

# Running Tests

Unit tests are implemented using **pytest**.

Run:

```
python -m pytest
```

Expected output:

```
3 passed in 0.10s
```

---

# Health Monitoring

Each service exposes a health endpoint:

```
/health
```

Example:

```
http://localhost:5001/health
http://localhost:5002/health
http://localhost:5003/health
```

---

# Key Features

* Event-driven architecture
* Saga orchestration pattern
* Automatic rollback using compensation
* Dead Letter Queue support
* Idempotent message processing
* Health endpoints for monitoring
* Docker-based infrastructure
* Local AWS simulation via LocalStack
* Unit testing with pytest

---

# Real-World Relevance

This project demonstrates patterns used in **large-scale distributed systems**.

Companies using similar approaches:

* Uber
* Netflix
* Amazon
* Shopify
* Airbnb

Saga orchestration enables reliable workflows across multiple microservices.

---


# Conclusion

This system demonstrates a **fully functional event-driven microservices architecture** implementing the **Saga pattern with compensation**.