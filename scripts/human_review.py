import asyncio
import json
import uuid

from pathlib import Path

from scripts.multi_turn import (
    execute_turn,
    session_service,
    APP_NAME,
    USER_ID
)

from scripts.feedback_schema import HumanFeedback


BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "reviewed_investigations"

OUTPUT_DIR.mkdir(exist_ok=True)


async def main():

    case_id = "CASE_001"

    session_id = str(uuid.uuid4())

    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,

        state={
            "case_id": case_id,
            "investigation_status": "started"
        }
    )

    complaint = """
    My customer ID is C001.

    I have been charged £25 even though
    someone previously told me that I would
    not have to pay this fee.

    Please investigate.
    """

    original = await execute_turn(
        session_id,
        complaint
    )

    print("\nORIGINAL INVESTIGATION")
    print(original["response"])

    print("\nTOOLS USED")
    print(original["tools_called"])

    decision = input(
        "\nDo you want to request a correction? (y/n): "
    ).strip().lower()

    feedback = None
    revised = None

    if decision == "y":

        correction = input(
            "Enter reviewer correction: "
        ).strip()

        evidence_reference = input(
            "Enter evidence reference: "
        ).strip()

        missing_tool = input(
            "Enter missing tool name: "
        ).strip()

        feedback = HumanFeedback(
            case_id=case_id,
            reviewer_id="REVIEWER_001",
            review_status="corrected",
            failure_category="missing_evidence",
            affected_agent="complaint_investigator",
            missing_tool=missing_tool,
            evidence_reference=evidence_reference,
            correction=correction,
            severity="medium",
            memory_candidate=True
        )

        reviewer_message = f"""
        A human reviewer has requested
        additional investigation.

        Correction:
        {feedback.correction}

        Relevant evidence reference:
        {feedback.evidence_reference}

        Retrieve and independently verify
        the relevant evidence using available tools.

        Revise your findings only if supported
        by the retrieved evidence.
        """

        revised = await execute_turn(
            session_id,
            reviewer_message
        )

        print("\nREVISED INVESTIGATION")
        print(revised["response"])

        print("\nADDITIONAL TOOLS USED")
        print(revised["tools_called"])            

    investigation_record = {

        "case_id": case_id,

        "session_id": session_id,

        "original_investigation": original,

        "human_feedback": (
            feedback.model_dump(mode="json")
            if feedback else None
        ),

        "revised_investigation": revised,

        "memory_status": (
            "pending_validation"
            if feedback else "not_proposed"
        )
    }

    file_path = OUTPUT_DIR / f"{session_id}.json"

    with open(file_path, "w", encoding="utf-8") as file:

        json.dump(
            investigation_record,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )

    print("\nInvestigation saved:", file_path)


if __name__ == "__main__":
    asyncio.run(main())        