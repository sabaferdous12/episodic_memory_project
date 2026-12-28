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

load_dotenv(
    BASE_DIR / "complaint_agent" / ".env"
)

from complaint_agent.agent import root_agent


APP_NAME = "complaint_agent"
USER_ID = "USER_001"

TRACE_DIR = BASE_DIR / "execution_traces"

TRACE_DIR.mkdir(exist_ok=True)


session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)


async def capture_investigation(complaint, case_id):

    session_id = str(uuid.uuid4())

    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
        state={
            "case_id": case_id
        }
    )

    message = types.Content(
        role="user",
        parts=[types.Part(text=complaint)]
    )

    trace = {
        "case_id": case_id,
        "session_id": session_id,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "agent_name": root_agent.name,
        "complaint": complaint,
        "events": [],
        "tools_called": [],
        "final_response": None,
        "human_feedback": None,
        "execution_status": "started"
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
                "author": event.author,
                "timestamp": event.timestamp,
                "tool_calls": [],
                "tool_responses": []
            }

            for call in event.get_function_calls():

                event_record["tool_calls"].append({
                    "call_id": call.id,
                    "name": call.name,
                    "arguments": call.args
                })

                trace["tools_called"].append(call.name)

                print("Calling:", call.name)

            for response in event.get_function_responses():

                event_record["tool_responses"].append({
                    "call_id": response.id,
                    "name": response.name,
                    "result": response.response
                })

                print("Received:", response.name)

            if event.error_code:
                event_record["error"] = event.error_code
                trace["execution_status"] = "failed"

            if event.is_final_response():

                if event.content and event.content.parts:

                    text = "".join(
                        part.text
                        for part in event.content.parts
                        if part.text and not part.thought
                    )

                    if text:
                        trace["final_response"] = text

            trace["events"].append(event_record)

        if trace["execution_status"] != "failed":
            trace["execution_status"] = (
                "completed"
                if trace["final_response"]
                else "incomplete"
            )

    except Exception as exc:

        trace["execution_status"] = "failed"
        trace["error_type"] = type(exc).__name__
        raise

    finally:

        trace["latency_seconds"] = round(
            time.perf_counter() - start_time,
            3
        )

        file_path = TRACE_DIR / f"{session_id}.json"

        with open(file_path, "w", encoding="utf-8") as file:

            json.dump(
                trace,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

        print("\nTrace saved:", file_path)

    return trace


async def main():

    complaint = """
    My customer ID is C001.
    Someone from your bank told me that
    I would not have to pay the £25 charge.
    Please investigate.
    """

    trace = await capture_investigation(
        complaint=complaint,
        case_id="CASE_001"
    )

    print("\nTOOLS USED:")
    print(trace["tools_called"])

    print("\nFINAL RESPONSE:")
    print(trace["final_response"])

    print("\nLATENCY:")
    print(trace["latency_seconds"])


if __name__ == "__main__":
    asyncio.run(main())