import asyncio
import json
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / "complaint_system" / ".env")

from complaint_system.agent import root_agent

APP_NAME = "complaint_system"
USER_ID = "test_user"

TRACE_DIR = BASE_DIR / "traces"
TRACE_DIR.mkdir(exist_ok=True)

session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

async def run_with_trace(query: str):

    trace_id = str(uuid.uuid4())
    session_id = str(uuid.uuid4())

    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id
    )

    message = types.Content(
        role="user",
        parts=[types.Part(text=query)]
    )

    trace = {
        "trace_id": trace_id,
        "session_id": session_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": query,
        "events": [],
        "execution_status": "running",
        "verified_outcome": None
    }

    start_time = time.perf_counter()

    try:
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session_id,
            new_message=message
        ):

            event_record = {
                "event_id": event.id,
                "invocation_id": event.invocation_id,
                "agent": event.author,
                "timestamp": event.timestamp,
                "elapsed_seconds": round(
                    time.perf_counter() - start_time, 3
                ),
                "tool_calls": [],
                "tool_responses": [],
                "state_changes": {},
                "text": [],
                "error": getattr(event, "error_code", None)
            }

            for call in event.get_function_calls():

                event_record["tool_calls"].append({
                    "call_id": call.id,
                    "tool_name": call.name,
                    "arguments": call.args
                })

                print(
                    f"{event.author} called {call.name}"
                )

            for response in event.get_function_responses():

                event_record["tool_responses"].append({
                    "call_id": response.id,
                    "tool_name": response.name,
                    "result": response.response
                })

            if event.actions and event.actions.state_delta:

                event_record["state_changes"] = (
                    event.actions.state_delta
                )

            if event.content and event.content.parts:

                for part in event.content.parts:

                    if part.text and not part.thought:
                        event_record["text"].append(part.text)

            trace["events"].append(event_record)

        trace["execution_status"] = (
            "completed_with_errors"
            if any(e["error"] for e in trace["events"])
            else "completed"
        )

    except Exception as exc:

        trace["execution_status"] = "failed"
        trace["error_type"] = type(exc).__name__
        trace["error_message"] = str(exc)

    trace["total_duration_seconds"] = round(
        time.perf_counter() - start_time, 3
    )

    session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id
    )

    trace["final_state"] = session.state if session else {}

    file_path = TRACE_DIR / f"{trace_id}.json"

    with open(file_path, "w", encoding="utf-8") as file:

        json.dump(
            trace,
            file,
            indent=4,
            default=str,
            ensure_ascii=False
        )

    print(f"\nTrace saved at {file_path}")

    return trace

async def main():

    complaints = [

        "My customer ID is C001. I have been charged "
        "twice for a £25 Tesco transaction.",

        "My customer ID is C002. Amazon has charged "
        "me twice for £65. Please investigate.",

        "My customer ID is C999. I have been "
        "charged twice for a Tesco purchase."
    ]

    for complaint in complaints:

        print("\n" + "=" * 60)

        print("Processing:", complaint)

        trace = await run_with_trace(complaint)

        print(
            "Execution status:",
            trace["execution_status"]
        )

        print(
            "Total events:",
            len(trace["events"])
        )

        print(
            "Duration:",
            trace["total_duration_seconds"]
        )

        print(
            "Resolution:",
            trace["final_state"].get("resolution")
        )


if __name__ == "__main__":

    asyncio.run(main())