import json
import pandas as pd

from pathlib import Path

trace_dir = Path(__file__).resolve().parent / "traces"

records = []

for file_path in trace_dir.glob("*.json"):

    with open(file_path, encoding="utf-8") as file:
        trace = json.load(file)

    events = trace["events"]

    tools = [
        call["tool_name"]
        for event in events
        for call in event["tool_calls"]
    ]

    agents = {
        event["agent"]
        for event in events
    }

    resolution = trace["final_state"].get(
        "resolution"
    ) or {}

    records.append({
        "trace_id": trace["trace_id"],
        "status": trace["execution_status"],
        "duration": trace["total_duration_seconds"],
        "event_count": len(events),
        "agent_count": len(agents),
        "tool_call_count": len(tools),
        "unique_tools": len(set(tools)),
        "decision": (
            resolution.get("decision")
            if isinstance(resolution, dict)
            else None
        ),
        "verified_outcome": trace["verified_outcome"]
    })

df = pd.DataFrame(records)

print(df.to_string(index=False))

if not df.empty:

    print("\nAverage latency:", df["duration"].mean())

    print("\nP95 latency:", df["duration"].quantile(0.95))

    print("\nAverage tool calls:", df["tool_call_count"].mean())

    print("\nDecision distribution:")

    print(df["decision"].value_counts(dropna=False))

    df.to_csv("trace_summary.csv", index=False)