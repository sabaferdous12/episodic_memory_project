import json
import shutil

from pathlib import Path

from memory.store import MemoryStore

from memory.feature_extractor import (
    extract_features_from_trace
)


BASE_DIR = Path(__file__).resolve().parent

memory_path = BASE_DIR / "episodic_memory.json"

backup_path = BASE_DIR / "episodic_memory_backup.json"


if not memory_path.exists():
    raise FileNotFoundError("Memory store not found")


if not backup_path.exists():

    shutil.copy2(memory_path, backup_path)

    print("Backup created.")


store = MemoryStore(memory_path)

memories = store.load()

updated = 0


for memory in memories:

    trace_path = (
        BASE_DIR
        / "traces"
        / f"{memory.source_trace_id}.json"
    )

    if not trace_path.exists():

        print("Missing trace:", memory.memory_id)

        continue

    with open(trace_path, encoding="utf-8") as file:

        trace = json.load(file)

    features = extract_features_from_trace(trace)

    if not features:

        print("No valid features:", memory.memory_id)

        continue

    memory.evidence_features = features

    updated += 1

    print("\nUpdated:", memory.memory_id)

    print(features)


store.save(memories)

print("\nTotal memories:", len(memories))

print("Updated memories:", updated)