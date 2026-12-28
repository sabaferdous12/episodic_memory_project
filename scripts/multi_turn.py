import asyncio
import uuid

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

session_service = InMemorySessionService()


runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

async def execute_turn(session_id, message_text):

    message = types.Content(
        role="user",
        parts=[types.Part(text=message_text)]
    )

    final_response = None
    tools_called = []
    tool_results = []
    invocation_id = None

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message
    ):

        invocation_id = event.invocation_id

        if event.error_code:
            raise RuntimeError(
                f"ADK execution failed: {event.error_code}"
            )

        for call in event.get_function_calls():

            tools_called.append(call.name)

            print(f"Tool requested: {call.name}")

        for response in event.get_function_responses():

            tool_results.append({
                "tool": response.name,
                "result": response.response
            })

        if event.is_final_response():

            if event.content and event.content.parts:

                text = "".join(
                    part.text
                    for part in event.content.parts
                    if part.text and not part.thought
                )

                if text:
                    final_response = text

    return {
        "invocation_id": invocation_id,
        "message": message_text,
        "tools_called": tools_called,
        "tool_results": tool_results,
        "response": final_response
    }

async def main():

    session_id = str(uuid.uuid4())

    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
        state={
            "case_id": "CASE_001",
            "investigation_status": "started"
        }
    )

    print("SESSION:", session_id)

    # First interaction
    turn_1 = await execute_turn(
        session_id,
        "I have been incorrectly charged £25."
    )

    print("\nFIRST RESPONSE")
    print(turn_1["response"])

    # Second interaction
    turn_2 = await execute_turn(
        session_id,
        "My customer ID is C001."
    )

    print("\nSECOND RESPONSE")
    print(turn_2["response"])

    # Third interaction
    turn_3 = await execute_turn(
        session_id,
        """
        I previously spoke to an adviser who
        promised to waive this fee.

        Can you check my call history?
        """
    )

    print("\nTHIRD RESPONSE")
    print(turn_3["response"])

    # Retrieve updated session
    session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id
    )

    print("\nSESSION STATE")
    print(session.state)

    print("\nTOTAL EVENTS")
    print(len(session.events))


if __name__ == "__main__":
    asyncio.run(main())