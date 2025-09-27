# Payment Webhook Listener

A robust FastAPI-based webhook listener service designed to handle payment events from various payment providers. This service follows clean architecture principles and provides secure webhook processing with automatic deduplication.

## Features

- **Secure Webhook Processing**: HMAC signature verification for webhook authenticity
- **Event Deduplication**: Automatic handling of duplicate events using unique event IDs
- **Clean Architecture**: Separation of concerns with domain, application, and infrastructure layers
- **Async Support**: Full async/await support for high-performance webhook processing
- **SQLite Database**: Lightweight database for event storage with automatic schema creation
- **RESTful API**: Clean endpoints for webhook reception and event retrieval

## Quick Start

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Installation

1. Clone the repository and navigate to the project directory
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -e .
   ```

### Running the Application

Start the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, you can access:
- **Interactive API docs**: `http://localhost:8000/docs`
- **ReDoc documentation**: `http://localhost:8000/redoc`

## API Endpoints

### POST /webhook/payments

Receives payment webhook events from payment providers.

**Headers:**
- `Content-Type: application/json`
- `X-Razorpay-Signature: <hmac_signature>` (for production) or `TEST_SIGNATURE` (for testing)

**Request Body:**
JSON payload containing payment event data (Razorpay-compatible format)

**Responses:**
- `200 OK`: Event processed successfully or duplicate ignored
- `400 Bad Request`: Invalid JSON or missing required fields
- `403 Forbidden`: Invalid or missing signature

### GET /payments/{payment_id}/events

Retrieves all events for a specific payment ID, sorted chronologically.

**Parameters:**
- `payment_id` (path): The payment identifier

**Response:**
```json
[
  {
    "event_type": "payment_authorized",
    "received_at": "2025-01-08T12:00:00Z"
  },
  {
    "event_type": "payment_captured", 
    "received_at": "2025-01-08T12:01:23Z"
  }
]
```

## Testing

Run the test script to verify API functionality:

```bash
python test_apis.py
```

Make sure the server is running before executing tests.

## Configuration

The application uses environment variables for configuration:

- `DATABASE_URL`: Database connection string (default: `sqlite+aiosqlite:///./app.db`)
- `WEBHOOK_SHARED_SECRET`: Secret key for webhook signature verification (default: `test_secret`)

## Architecture

The application follows clean architecture principles:

- **Domain Layer** (`app/domain/`): Core business models and interfaces
- **Application Layer** (`app/application/`): Business logic and use cases
- **Infrastructure Layer** (`app/adapters/`): Database and external service implementations
- **Presentation Layer** (`app/presentation/`): API routes and HTTP handling

## Database Schema

The service automatically creates a SQLite database with the following schema:

- **payment_events** table:
  - `event_id` (PRIMARY KEY): Unique identifier for each event
  - `payment_id`: Payment identifier (indexed)
  - `event_type`: Type of payment event
  - `payload`: Full JSON payload from webhook
  - `received_at`: Timestamp when event was received

## Security Features

- **HMAC Signature Verification**: Ensures webhook authenticity
- **Idempotent Processing**: Duplicate events are safely ignored
- **Input Validation**: Comprehensive validation of incoming webhook data
- **Error Handling**: Graceful handling of malformed requests

## Development

### Project Structure

```
app/
├── domain/           # Business models and interfaces
├── application/      # Business logic and services
├── adapters/         # Database and external integrations
├── presentation/     # API routes and HTTP handling
├── config.py         # Application configuration
└── main.py          # Application entry point
```

### Adding New Features

1. Define domain models in `app/domain/models.py`
2. Create interfaces in `app/domain/ports.py`
3. Implement business logic in `app/application/services.py`
4. Add database implementations in `app/adapters/`
5. Create API endpoints in `app/presentation/routes.py`

## License

This project is part of a backend developer assessment.