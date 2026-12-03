PayFlow — Enterprise Payment Processing Platform

A production-style digital banking and payment processing backend built with Python, FastAPI, PostgreSQL, Kafka, Redis, and Celery.

<p align="center">
  <img src="https://raw.githubusercontent.com/ManibalaSinha/ENTERPRISE-TRANSACTION-PLATFORM/main/backend/app/assets/cloudshell.png" width="600" />
  <img src="https://raw.githubusercontent.com/ManibalaSinha/ENTERPRISE-TRANSACTION-PLATFORM/main/backend/app/assets/PaymentFlow.png" width="600" />
  <img src="https://raw.githubusercontent.com/ManibalaSinha/ENTERPRISE-TRANSACTION-PLATFORM/main/backend/app/assets/InitiatePayment.png" width="600" />
  <img src="https://raw.githubusercontent.com/ManibalaSinha/ENTERPRISE-TRANSACTION-PLATFORM/main/backend/app/assets/userDetails.png" width="600" />
  <img src="https://raw.githubusercontent.com/ManibalaSinha/ENTERPRISE-TRANSACTION-PLATFORM/main/backend/app/assets/RetrievedData.png" width="600" />
  <img src="https://raw.githubusercontent.com/ManibalaSinha/ENTERPRISE-TRANSACTION-PLATFORM/main/backend/app/assets/RetrievingUrl.png" width="600" />
</p>


---

Overview

PayFlow is a backend payment processing platform designed to simulate the engineering challenges of modern banking and fintech systems.

It implements secure payment workflows, transaction consistency, duplicate-payment protection, retry mechanisms, and reconciliation processes.

The platform focuses on the engineering principles required to build reliable financial systems:

- Financial transaction integrity
- Idempotent API operations
- ACID-compliant database transactions
- Fault tolerance and recovery
- Event-driven asynchronous processing
- Secure authentication and authorization
- Scalable backend architecture

The primary engineering objective is to ensure that payment operations remain consistent, recoverable, and reliable even when requests fail or are repeated.

Core Features

1. Payment Processing

Implements payment creation, processing, and transaction status tracking.

Endpoint| Description
"POST /initiate-payment"| Initiates an idempotent payment
"GET /payment-status/{payment_id}"| Retrieves payment status
"POST /reconcile"| Runs payment reconciliation

Payment operations include:

- Payment creation and validation
- Unique idempotency keys
- Payment status transitions
- Transaction history
- Payment attempt tracking

2. Idempotency and Duplicate Protection

Financial APIs must handle repeated requests safely.

PayFlow implements idempotency protection to prevent duplicate payment processing when clients retry requests.

The system uses unique request keys to identify previously processed payment operations.

This helps protect against:

- Duplicate API requests
- Network interruptions
- Client-side retries
- Repeated payment submissions

3. Transaction Consistency and ACID Guarantees

PostgreSQL provides transactional persistence for financial operations.

The implementation focuses on:

- Atomicity: related database operations succeed or fail together.
- Consistency: database constraints preserve valid transaction states.
- Isolation: concurrent transactions are handled safely.
- Durability: committed transactions persist in the database.

Database rollback protects transaction integrity when an operation fails.

4. Retry Mechanism and Fault Tolerance

Transient failures should not automatically result in permanently failed operations.

PayFlow implements retry handling with exponential backoff.

Example retry schedule:

Attempt| Delay
First retry| 1 second
Second retry| 2 seconds
Third retry| 4 seconds

The retry mechanism supports recovery from temporary processing failures while idempotency protection helps prevent duplicate operations.

5. Payment Reconciliation Engine

The reconciliation workflow identifies inconsistent, failed, or incomplete payment operations.

"POST /reconcile"

The reconciliation process supports:

- Batch payment processing
- Payment status verification
- Failed transaction identification
- Recovery and reconciliation workflows
- Transaction history consistency

6. Secure Authentication

Security is integrated into the backend architecture.

Implemented security features include:

- JWT-based authentication
- Secure password hashing using Passlib
- Protected API endpoints
- Role-based access control architecture

7. Event-Driven Architecture

Kafka supports asynchronous communication between payment processing components.

Payment lifecycle events:

payment.created
       |
       v
payment.validated
       |
       v
payment.processed
       |
       v
payment.settled
       |
       v
payment.reconciled

Failure and recovery events:

payment.failed
       |
       v
payment.retry
       |
       v
payment.reconciled

This event-driven design separates payment operations from downstream processing and supports asynchronous workflows.

8. Background Processing and Caching

The architecture integrates Redis and Celery for caching and background task execution.

- Redis: caching and fast data access.
- Celery: background task processing.
- Kafka: event-driven communication.
- PostgreSQL: persistent financial transaction storage.

---

System Architecture

                 CLIENT APPLICATION
                         |
                         v
                  FASTAPI API
                         |
                         v
                  PAYMENT SERVICE
                         |
            +------------+------------+
            |            |            |
            v            v            v
        PostgreSQL     Kafka        Redis
        Database     Event Bus      Cache
            |            |            |
            |            v            |
            |       Event Consumers   |
            |            |            |
            |            v            |
            +------ Celery Workers ---+
                         |
                         v
                 Background Tasks
                         |
                         v
                Logging / Monitoring

Database Design

The payment data model separates payment records, retry attempts, idempotency protection, and account transaction history.

payments
    |
    +---- payment_attempts
    |       |
    |       +---- Retry and attempt tracking
    |
    +---- idempotency_key
    |       |
    |       +---- Duplicate-payment protection
    |
    +---- transactions
            |
            +---- Account transaction history

---

Engineering Design Principles

PayFlow follows several backend engineering principles:

Principle| Implementation
Separation of concerns| API, service, database layers
Data integrity| PostgreSQL transactions
Idempotency| Unique payment request keys
Fault tolerance| Exponential backoff and recovery
Security| JWT and password hashing
Scalability| Stateless API architecture
Asynchronous processing| Kafka and Celery
Persistence| PostgreSQL and SQLAlchemy

Technology Stack

Category| Technology
Language| Python
Backend framework| FastAPI
API server| Uvicorn
Database| PostgreSQL
ORM| SQLAlchemy
Authentication| JWT, Python-JOSE
Password security| Passlib
Event streaming| Apache Kafka
Caching| Redis
Background jobs| Celery
Containerization| Docker, Docker Compose
Validation| Pydantic
Frontend| React, TypeScript

Project Structure

PayFlow/
│
├── backend/
│   ├── api/             # API route handlers
│   ├── core/            # Configuration and security
│   ├── models/          # SQLAlchemy database models
│   ├── schemas/         # Pydantic request/response schemas
│   ├── services/        # Payment business logic
│   ├── db/              # Database configuration
│   └── main.py          # FastAPI application entry point
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md

Getting Started

Prerequisites

- Python 3.11+
- Docker and Docker Compose
- PostgreSQL
- Redis
- Kafka (for event-driven workflows)

1. Clone the repository

git clone https://github.com/ManibalaSinha/PayFlow.git

cd PayFlow

2. Create a virtual environment

python -m venv venv

Activate it:

macOS / Linux

source venv/bin/activate

Windows

venv\Scripts\activate

3. Install dependencies

pip install -r requirements.txt

4. Configure environment variables

Create a ".env" file in the project root.

Configure the database connection, authentication secret, and service credentials according to the application's configuration.

Example:

POSTGRES_USER=your_db_user
POSTGRES_PASSWORD=your_db_password
POSTGRES_DB=payflow
DATABASE_URL=postgresql+psycopg://your_db_user:your_db_password@localhost:5432/payflow

SECRET_KEY=replace_with_a_secure_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

Use your application's actual environment variable names and connection format.

Never commit ".env" or production credentials to GitHub.

5. Run the application

With Docker Compose:

docker compose up --build

Or run the API directly using Uvicorn, using the application's configured entry point:

uvicorn backend.main:app --reload

6. Access the API

Once the application is running:

Resource| URL
API| http://localhost:8000
Swagger documentation| http://localhost:8000/docs
ReDoc documentation| http://localhost:8000/redoc

---

API Example

Initiate a Payment

Request

POST /initiate-payment
Content-Type: application/json

{
  "amount": 100,
  "currency": "USD",
  "idempotency_key": "abc123"
}

Illustrative response

{
  "payment_id": "uuid",
  "status": "pending"
}

The actual response depends on the payment processing state and API schema.

---

Reliability and Scalability

PayFlow addresses several challenges encountered in financial backend systems:

- Duplicate requests and idempotent processing.
- Concurrent database transactions.
- Transient service failures.
- Retry and recovery workflows.
- Asynchronous event processing.
- Persistent transaction records.
- Separation of API operations and background workloads.

The stateless API design supports horizontal scaling, while PostgreSQL maintains persistent transaction records.

---

Future Enhancements

Potential extensions include:

- External payment gateway integration.
- Fraud detection and risk scoring.
- Advanced rate limiting and throttling.
- Payment analytics dashboard.
- Expanded automated integration testing.
- CI/CD pipeline improvements.

---

What This Project Demonstrates

PayFlow demonstrates practical backend engineering capabilities in:

- Python and FastAPI application development.
- REST API design and implementation.
- Financial transaction processing.
- Database consistency and transaction management.
- Idempotency and distributed-system reliability.
- Retry mechanisms and fault recovery.
- Event-driven system architecture.
- Authentication and API security.
- Containerized application development.

The project is designed around a central principle:

Reliable financial systems must preserve transaction integrity, prevent duplicate operations, and recover safely from failures.

---

Author

Manibala Sinha

Python Backend Engineer | FastAPI | PostgreSQL | Distributed Systems

- GitHub: https://github.com/ManibalaSinha
- Repository: https://github.com/ManibalaSinha/PayFlow