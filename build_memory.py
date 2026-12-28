import json

from pathlib import Path

from memory.extractor import extract_experience
from memory.store import MemoryStore


BASE_DIR = Path(__file__).resolve().parent

TRACE_DIR = BASE_DIR / "traces"

store = MemoryStore(
    BASE_DIR / "episodic_memory.json"
)


for file_path in TRACE_DIR.glob("*.json"):

    with open(file_path, encoding="utf-8") as file:

        trace = json.load(file)

    experience = extract_experience(trace)

    added = store.add(experience)

    if added:

        print("\nNew experience created")

        print(
            "Memory ID:",
            experience.memory_id
        )

        print(
            "Decision:",
            experience.decision
        )

        print(
            "Observations:",
            experience.observations
        )

        print(
            "Actions:",
            experience.actions
        )

        print(
            "Status:",
            experience.memory_status
        )


print("\nTotal memories:", len(store.load()))

print(
    "Active memories:",
    len(store.get_active_memories())
) 