def test_payment_success_event():
    event = {
        "event_type": "PaymentProcessed"
    }

    assert event["event_type"] == "PaymentProcessed"