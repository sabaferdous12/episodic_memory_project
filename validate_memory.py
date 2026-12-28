import json

from pathlib import Path

from memory.store import MemoryStore


BASE_DIR = Path(__file__).resolve().parent

store = MemoryStore(
    BASE_DIR / "episodic_memory.json"
)

GOLDEN_CASES = {

    "C001": {
        "decision": "RECOMMEND_REFUND",
        "amount_pence": 2500,
        "lesson": (
            "Verify settlement status, merchant, amount "
            "and matching payment references before "
            "recommending a duplicate payment refund."
        )
    },

    "C002": {
        "decision": "MANUAL_REVIEW",
        "amount_pence": 0,
        "lesson": (
            "A single matching transaction does not "
            "establish a duplicate payment."
        )
    },

    "C999": {
        "decision": "MANUAL_REVIEW",
        "amount_pence": 0,
        "lesson": (
            "Missing customer evidence requires "
            "additional investigation."
        )
    }
}


memories = store.load()


for memory in memories:

    trace_path = (
        BASE_DIR / "traces" /
        f"{memory.source_trace_id}.json"
    )

    if not trace_path.exists():
        continue

    with open(trace_path, encoding="utf-8") as file:

        trace = json.load(file)

    if trace.get("execution_status") != "completed":
        continue

    query = trace.get("query", "")

    resolution = trace.get(
        "final_state", {}
    ).get("resolution") or {}

    if not isinstance(resolution, dict):
        continue

    matches = [
        customer_id
        for customer_id in GOLDEN_CASES
        if customer_id in query
    ]

    if len(matches) != 1:
        continue

    expected = GOLDEN_CASES[matches[0]]

    correct = (
        resolution.get("decision") == expected["decision"]
        and resolution.get("amount_pence")
        == expected["amount_pence"]
    )

    if correct:

        memory.outcome = "verified_success"

        memory.lesson = expected["lesson"]

        memory.memory_status = "active"

    else:

        memory.outcome = "verified_failure"

        memory.lesson = None

        memory.memory_status = "pending_review"


store.save(memories)

print("Memory validation completed.")

print("Total memories:", len(store.load()))

print(
    "Active memories:",
    len(store.get_active_memories())
)