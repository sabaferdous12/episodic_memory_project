def get_customer_transactions(customer_id: str) -> dict:
    """
    Retrieve transactions for a customer.

    Args:
        customer_id: Unique customer identifier.
    """

    database = {
        "C001": [
            {
                "transaction_id": "T101",
                "merchant": "Tesco",
                "amount": 25.00,
                "date": "2026-12-15",
                "payment_reference": "PAY001",
                "status": "settled"
            },
            {
                "transaction_id": "T102",
                "merchant": "Tesco",
                "amount": 25.00,
                "date": "2026-12-15",
                "payment_reference": "PAY001",
                "status": "settled"
            }
        ],
        "C002": [
            {
                "transaction_id": "T201",
                "merchant": "Amazon",
                "amount": 65.00,
                "date": "2026-12-16",
                "payment_reference": "PAY002",
                "status": "settled"
            }
        ]
    }

    if customer_id not in database:
        return {
            "status": "not_found",
            "customer_id": customer_id
        }

    return {
        "status": "success",
        "customer_id": customer_id,
        "transactions": database[customer_id]
    }


def retrieve_policy(complaint_type: str) -> dict:
    """
    Retrieve the relevant fictional banking procedure.

    Args:
        complaint_type: Complaint category.
    """

    policies = {
        "duplicate_payment": {
            "policy_id": "POL001",
            "policy_version": "1.0",
            "rules": [
                "Both payments must be settled.",
                "Payment references must match.",
                "Merchant and amount must match.",
                "Only one duplicate amount may be refunded.",
                "Refunds require approval before execution."
            ]
        }
    }

    if complaint_type not in policies:
        return {
            "status": "not_found"
        }

    return {
        "status": "success",
        "policy": policies[complaint_type]
    }