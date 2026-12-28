import json
import pandas as pd

from pathlib import Path


trace_directory = (
    Path(__file__).parent / "execution_traces"
)

records = []

for file in trace_directory.glob("*.json"):

    with open(file, encoding="utf-8") as f:
        trace = json.load(f)

    records.append({
        "case_id": trace["case_id"],
        "session_id": trace["session_id"],
        "agent": trace["agent_name"],
        "tools_used": trace["tools_called"],
        "number_of_tools": len(trace["tools_called"]),
        "call_history_requested": (
            "get_call_history" in trace["tools_called"]
        ),
        "latency": trace["latency_seconds"],
        "status": trace["execution_status"]
    })


df = pd.DataFrame(records)

print(df)

if not df.empty:

    print("\nAverage latency:")
    print(df["latency"].mean())

    print("\nP95 latency:")
    print(df["latency"].quantile(0.95))

    print("\nAverage number of tool calls:")
    print(df["number_of_tools"].mean())

    print("\nCall history request rate:")
    print(df["call_history_requested"].mean())