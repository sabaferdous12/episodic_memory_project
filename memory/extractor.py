from .schema import EpisodicMemory
from .feature_extractor import (
    extract_features_from_trace
)

def extract_experience(trace: dict) -> EpisodicMemory:

    events = trace.get("events", [])

    final_state = trace.get("final_state", {})

    resolution = final_state.get("resolution") or {}

    if not isinstance(resolution, dict):
        resolution = {}

    decision = resolution.get(
        "decision",
        "UNKNOWN"
    )

    actions = []

    observations = []

    policy_version = None

    for event in events:

        for call in event.get("tool_calls", []):

            actions.append(call["tool_name"])

        for response in event.get("tool_responses", []):

            tool_name = response.get("tool_name")

            result = response.get("result") or {}

            if not isinstance(result, dict):
                continue

            if tool_name == "get_customer_transactions":

                if result.get("status") == "not_found":

                    observations.append(
                        "Customer evidence unavailable"
                    )

                elif result.get("status") == "success":

                    transactions = result.get(
                        "transactions", []
                    )

                    observations.append(
                        f"{len(transactions)} transactions retrieved"
                    )

                    settled = [
                        t for t in transactions
                        if t.get("status") == "settled"
                    ]

                    observations.append(
                        f"{len(settled)} settled transactions"
                    )

                    references = [
                        t["payment_reference"]
                        for t in settled
                        if t.get("payment_reference")
                    ]

                    if len(references) > len(set(references)):

                        observations.append(
                            "Repeated payment reference identified"
                        )

            elif tool_name == "retrieve_policy":

                policy = result.get("policy") or {}

                policy_version = policy.get("policy_version")

                if policy_version:

                    observations.append(
                        "Relevant procedure retrieved"
                    )

    evidence_features = extract_features_from_trace(trace)

    return EpisodicMemory(
        source_trace_id=trace["trace_id"],

        category="duplicate_payment",

        situation="Customer reported a possible duplicate payment",

        observations=observations,

        actions=actions,

        evidence_features=evidence_features,

        decision=decision,

        policy_version=policy_version,

        duration_seconds=trace.get(
            "total_duration_seconds", 0
        )
    )