import asyncio

from pathlib import Path
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv(
    Path(__file__).parent / "complaint_agent" / ".env"
)

from complaint_agent.agent import root_agent


APP_NAME = "complaint_agent"

USER_ID = "USER_001"

SESSION_ID = "SESSION_001"

session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)
async def investigate_complaint():

    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        state={
            "case_id": "CASE_001",
            "investigation_status": "started"
        }
    )

    print("Session created:", session.id)

    complaint = """
    My customer ID is C001.

    I have been charged £25 even though
    your adviser promised to waive this fee.

    Please investigate.
    """

    message = types.Content(
        role="user",
        parts=[types.Part(text=complaint)]
    )

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=message
    ):

        print("\n------------------------")
        print("Event ID:", event.id)
        print("Author:", event.author)
        print("Invocation ID:", event.invocation_id)

        for call in event.get_function_calls():

            print("TOOL CALL:", call.name)
            print("Arguments:", call.args)

        for response in event.get_function_responses():

            print("TOOL RESPONSE:", response.name)
            print("Result:", response.response)

        if event.is_final_response():

            if event.content and event.content.parts:

                for part in event.content.parts:

                    if part.text and not part.thought:
                        print("\nFINAL RESPONSE:")
                        print(part.text)

if __name__ == "__main__":
    asyncio.run(investigate_complaint())                       