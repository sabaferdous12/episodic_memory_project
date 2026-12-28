from collections import Counter


def extract_transaction_features(response: dict) -> dict:

    if not isinstance(response, dict):
        return {}

    status = response.get("status")

    if status == "not_found":

        return {
            "evidence_available": False
        }

    if status != "success":
        return {}

    transactions = response.get("transactions")

    if not isinstance(transactions, list):
        return {}

    if not all(isinstance(t, dict) for t in transactions):
        return {}

    features = {
        "evidence_available": True,
        "transaction_count": len(transactions)
    }

    statuses = [
        t.get("status")
        for t in transactions
    ]

    if all(isinstance(s, str) and s for s in statuses):

        features["settled_count"] = sum(
            status == "settled"
            for status in statuses
        )

        features["pending_present"] = any(
            status == "pending"
            for status in statuses
        )

    references = [
        t.get("payment_reference")
        for t in transactions
    ]

    if (
        len(references) >= 2
        and all(isinstance(r, str) and r for r in references)
    ):

        reference_counts = Counter(references)

        features["matching_reference"] = any(
            count >= 2
            for count in reference_counts.values()
        )

    return features

def extract_features_from_trace(trace: dict) -> dict:

    events = trace.get("events", [])

    for event in reversed(events):

        responses = event.get("tool_responses", [])

        for response in reversed(responses):

            if (
                response.get("tool_name")
                == "get_customer_transactions"
            ):

                result = response.get("result")

                return extract_transaction_features(result)

    return {}