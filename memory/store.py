import json

from pathlib import Path

from .schema import EpisodicMemory


class MemoryStore:

    def __init__(self, file_path="episodic_memory.json"):

        self.file_path = Path(file_path)

        if not self.file_path.exists():

            self.file_path.write_text(
                "[]",
                encoding="utf-8"
            )

    def load(self):

        data = json.loads(
            self.file_path.read_text(encoding="utf-8")
        )

        return [
            EpisodicMemory.model_validate(item)
            for item in data
        ]

    def save(self, memories):

        data = [
            memory.model_dump(mode="json")
            for memory in memories
        ]

        self.file_path.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )

    def add(self, memory: EpisodicMemory):

        memories = self.load()

        existing_trace_ids = {
            item.source_trace_id
            for item in memories
        }

        if memory.source_trace_id in existing_trace_ids:

            print("Experience already exists.")

            return False

        memories.append(memory)

        self.save(memories)

        return True

    def get_active_memories(self):

        return [
            memory
            for memory in self.load()
            if memory.memory_status == "active"
            and memory.outcome != "unknown"
            and memory.lesson
        ]