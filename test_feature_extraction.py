import json

from pathlib import Path

from memory.store import MemoryStore

from memory.feature_extractor import (
    extract_features_from_trace
)


BASE_DIR = Path(__file__).resolve().parent

store = MemoryStore(
    BASE_DIR / "episodic_memory.json"
)


for memory in store.load():

    trace_path = (
        BASE_DIR
        / "traces"
        / f"{memory.source_trace_id}.json"
    )

    if not trace_path.exists():

        print("Missing trace:", trace_path)

        continue

    with open(trace_path, encoding="utf-8") as file:

        trace = json.load(file)

    features = extract_features_from_trace(trace)

    print("\n" + "=" * 60)

    print("Memory ID:", memory.memory_id)

    print("Decision:", memory.decision)

    print("Evidence features:")

    print(json.dumps(features, indent=4))