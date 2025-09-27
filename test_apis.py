#!/usr/bin/env python3

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_webhook_endpoint():
    print("Testing webhook endpoint...")
    
    with open("mock_payloads/payment_authorized.json", "r") as file:
        webhook_payload = file.read()
    
    request_headers = {
        "Content-Type": "application/json",
        "X-Razorpay-Signature": "TEST_SIGNATURE"
    }
    
    try:
        api_response = requests.post(
            f"{BASE_URL}/webhook/payments",
            headers=request_headers,
            data=webhook_payload
        )
        print(f"Status Code: {api_response.status_code}")
        print(f"Response: {api_response.json()}")
        return api_response.status_code == 200
    except Exception as error:
        print(f"Error: {error}")
        return False

def test_events_endpoint():
    print("\nTesting events endpoint...")
    
    try:
        api_response = requests.get(f"{BASE_URL}/payments/pay_014/events")
        print(f"Status Code: {api_response.status_code}")
        print(f"Response: {api_response.json()}")
        return api_response.status_code == 200
    except Exception as error:
        print(f"Error: {error}")
        return False

def test_invalid_signature():
    print("\nTesting invalid signature...")
    
    with open("mock_payloads/payment_authorized.json", "r") as file:
        webhook_payload = file.read()
    
    request_headers = {
        "Content-Type": "application/json",
        "X-Razorpay-Signature": "INVALID_SIGNATURE"
    }
    
    try:
        api_response = requests.post(
            f"{BASE_URL}/webhook/payments",
            headers=request_headers,
            data=webhook_payload
        )
        print(f"Status Code: {api_response.status_code}")
        print(f"Response: {api_response.json()}")
        return api_response.status_code == 403
    except Exception as error:
        print(f"Error: {error}")
        return False

if __name__ == "__main__":
    print("Starting API tests...")
    print("Make sure the server is running on http://localhost:8000")
    print("-" * 50)
    
    time.sleep(2)
    webhook_test_passed = test_webhook_endpoint()
    events_test_passed = test_events_endpoint()
    signature_test_passed = test_invalid_signature()
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print(f"Webhook endpoint: {'✓ PASS' if webhook_test_passed else '✗ FAIL'}")
    print(f"Events endpoint: {'✓ PASS' if events_test_passed else '✗ FAIL'}")
    print(f"Invalid signature test: {'✓ PASS' if signature_test_passed else '✗ FAIL'}")
    
    if all([webhook_test_passed, events_test_passed, signature_test_passed]):
        print("\n🎉 All tests passed!")
    else:
        print("\n❌ Some tests failed!")
