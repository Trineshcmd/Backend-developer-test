# API Documentation

## Overview

This document provides comprehensive documentation for the Payment Webhook Listener API. The service is designed to receive, validate, and store payment events from various payment providers in a secure and reliable manner.

## Base URL

```
http://localhost:8000
```

## Authentication

The API uses HMAC signature verification for webhook authentication. All webhook requests must include a valid signature in the `X-Razorpay-Signature` header.

### Signature Verification

For production environments, webhooks must include a valid HMAC-SHA256 signature:

```
X-Razorpay-Signature: <hmac_sha256(shared_secret, raw_body)>
```

For testing purposes, you can use:
```
X-Razorpay-Signature: TEST_SIGNATURE
```

## Endpoints

### 1. Webhook Endpoint

#### POST /webhook/payments

Receives and processes payment webhook events from payment providers.

**Request Headers:**
```
Content-Type: application/json
X-Razorpay-Signature: <signature>
```

**Request Body:**
The webhook payload should follow Razorpay's webhook format:

```json
{
  "event": "payment.authorized",
  "id": "evt_1234567890",
  "payload": {
    "payment": {
      "entity": {
        "id": "pay_014",
        "amount": 50000,
        "currency": "INR",
        "status": "authorized",
        "method": "card"
      }
    }
  }
}
```

**Alternative Format:**
```json
{
  "event_type": "payment_authorized",
  "event_id": "evt_1234567890",
  "payment_id": "pay_014",
  "amount": 50000,
  "currency": "INR"
}
```

**Success Response (200 OK):**
```json
{
  "status": "ok",
  "message": "Event processed successfully"
}
```

**Duplicate Event Response (200 OK):**
```json
{
  "status": "ok", 
  "message": "Duplicate event ignored"
}
```

**Error Responses:**

**400 Bad Request - Invalid JSON:**
```json
{
  "detail": "Invalid JSON"
}
```

**400 Bad Request - Missing Fields:**
```json
{
  "detail": "Missing required fields: event_type, event_id, or payment_id"
}
```

**403 Forbidden - Invalid Signature:**
```json
{
  "detail": "Invalid signature"
}
```

### 2. Events Retrieval Endpoint

#### GET /payments/{payment_id}/events

Retrieves all events for a specific payment ID, sorted chronologically by received timestamp.

**Path Parameters:**
- `payment_id` (string, required): The payment identifier

**Example Request:**
```
GET /payments/pay_014/events
```

**Success Response (200 OK):**
```json
[
  {
    "event_type": "payment_authorized",
    "received_at": "2025-01-08T12:00:00Z"
  },
  {
    "event_type": "payment_captured",
    "received_at": "2025-01-08T12:01:23Z"
  },
  {
    "event_type": "payment_failed",
    "received_at": "2025-01-08T12:02:15Z"
  }
]
```

**Empty Response (200 OK):**
```json
[]
```

## Data Models

### PaymentEvent

Represents a payment event stored in the system.

```json
{
  "event_id": "string",
  "payment_id": "string", 
  "event_type": "string",
  "payload": "object",
  "received_at": "datetime"
}
```

**Fields:**
- `event_id`: Unique identifier for the event (primary key)
- `payment_id`: Identifier of the payment this event relates to
- `event_type`: Type of payment event (e.g., "payment_authorized", "payment_captured")
- `payload`: Complete JSON payload received from the webhook
- `received_at`: ISO 8601 timestamp when the event was received

## Event Types

The system supports various payment event types. Common event types include:

- `payment_authorized`: Payment has been authorized but not captured
- `payment_captured`: Payment has been successfully captured
- `payment_failed`: Payment processing failed
- `payment_refunded`: Payment has been refunded
- `payment_disputed`: Payment is under dispute

## Error Handling

### HTTP Status Codes

- `200 OK`: Request processed successfully
- `400 Bad Request`: Invalid request data or malformed JSON
- `403 Forbidden`: Invalid or missing webhook signature
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

### Error Response Format

All error responses follow this format:

```json
{
  "detail": "Error message description"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. In production environments, consider implementing rate limiting to prevent abuse.

## Webhook Security

### Signature Verification Process

1. Extract the signature from the `X-Razorpay-Signature` header
2. Compute HMAC-SHA256 of the raw request body using the shared secret
3. Compare the computed signature with the provided signature using constant-time comparison
4. Reject the request if signatures don't match

### Best Practices

- Always verify webhook signatures in production
- Use HTTPS for all webhook communications
- Implement idempotency to handle duplicate events
- Log all webhook events for audit purposes
- Set up monitoring and alerting for failed webhooks

## Database Schema

### payment_events Table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| event_id | VARCHAR | PRIMARY KEY, UNIQUE | Unique event identifier |
| payment_id | VARCHAR | INDEX, NOT NULL | Payment identifier |
| event_type | VARCHAR | NOT NULL | Type of payment event |
| payload | JSON | NOT NULL | Complete webhook payload |
| received_at | DATETIME | NOT NULL | Event reception timestamp |

## Testing

### Test Script

Use the provided test script to verify API functionality:

```bash
python test_apis.py
```

### Manual Testing

1. Start the server: `uvicorn app.main:app --reload`
2. Send a test webhook using curl:

```bash
curl -X POST "http://localhost:8000/webhook/payments" \
  -H "Content-Type: application/json" \
  -H "X-Razorpay-Signature: TEST_SIGNATURE" \
  -d @mock_payloads/payment_authorized.json
```

3. Retrieve events:

```bash
curl "http://localhost:8000/payments/pay_014/events"
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./app.db` | Database connection string |
| `WEBHOOK_SHARED_SECRET` | `test_secret` | Secret for webhook signature verification |

### Production Considerations

- Use a production-grade database (PostgreSQL, MySQL)
- Set strong webhook secrets
- Enable HTTPS with valid SSL certificates
- Implement proper logging and monitoring
- Set up database backups
- Configure appropriate security headers

## Troubleshooting

### Common Issues

**Webhook signature verification fails:**
- Ensure the shared secret matches between sender and receiver
- Verify the signature is computed on the raw request body
- Check that the signature header is correctly formatted

**Duplicate events:**
- The system automatically handles duplicates by event_id
- Duplicate events return a 200 OK response with "Duplicate event ignored" message

**Database connection issues:**
- Verify the DATABASE_URL is correctly configured
- Ensure the database file has proper permissions
- Check that all required dependencies are installed

### Logs

The application logs important events and errors. Check the console output for debugging information.

## Support

For technical support or questions about this API, please refer to the project documentation or contact the development team.