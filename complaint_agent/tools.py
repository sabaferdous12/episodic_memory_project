from .mock_data import CUSTOMER_DATA


def get_transactions(customer_id: str) -> dict:
    """
    Retrieves financial transactions for a customer.

    Use this tool to investigate disputed charges,
    fees, payments and potentially duplicate transactions.

    Args:
        customer_id: Unique customer identifier.

    Returns:
        Transaction records and retrieval status.
    """

    print(f"TOOL CALLED: get_transactions({customer_id})")

    customer = CUSTOMER_DATA.get(customer_id)

    if customer is None:
        return {
            "status": "not_found",
            "message": "Customer unavailable"
        }

    return {
        "status": "success",
        "transactions": customer["transactions"]
    }



def get_customer_notes(customer_id: str) -> dict:
    """
    Retrieves historical customer account notes.

    Use this tool to investigate previous customer
    interactions, requests, recorded arrangements
    and information documented by bank employees.

    Args:
        customer_id: Unique customer identifier.

    Returns:
        Customer notes and retrieval status.
    """

    print(f"TOOL CALLED: get_customer_notes({customer_id})")

    customer = CUSTOMER_DATA.get(customer_id)

    if customer is None:
        return {
            "status": "not_found",
            "message": "Customer unavailable"
        }

    notes = customer["customer_notes"]

    return {
        "status": "success" if notes else "no_records",
        "notes": notes
    }


def get_call_history(customer_id: str) -> dict:
    """
    Retrieves historical customer call transcripts.

    Use this tool to investigate verbal agreements,
    previous telephone conversations, adviser promises,
    fee waivers and commitments made during calls.

    Args:
        customer_id: Unique customer identifier.

    Returns:
        Call transcripts and retrieval status.
    """

    print(f"TOOL CALLED: get_call_history({customer_id})")

    customer = CUSTOMER_DATA.get(customer_id)

    if customer is None:
        return {
            "status": "not_found",
            "message": "Customer unavailable"
        }

    calls = customer["call_history"]

    return {
        "status": "success" if calls else "no_records",
        "calls": calls
    }

