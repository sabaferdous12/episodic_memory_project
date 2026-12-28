from memory.retriever_v2 import EvidenceAwareRetriever

from memory.feature_extractor import (
    extract_transaction_features,
)

from memory.scoring import acceptance

from complaint_system.tools import (
    get_customer_transactions,
)


# ============================================================
# Expected memory identifiers
# ============================================================

M1 = "ac0da032-73cd-4559-8ed6-8e1006ac68ba"

M2 = "7e504e6a-3b27-4aac-9ece-0cc103587879"

M3 = "e095c2bc-73f8-4f3c-9df1-048c8ee7045a"


# ============================================================
# Integration test scenarios
# ============================================================

test_cases = [

    {
        "customer_id": "C001",

        "query": """
        Customer reported a duplicate card payment.
        Two settled transactions were identified.
        The payment references are identical.
        """,

        "expected_memory": M1,
    },

    {
        "customer_id": "C002",

        "query": """
        Customer reported a duplicate card payment.
        Only one settled payment was retrieved.
        No second transaction was identified.
        """,

        "expected_memory": M2,
    },

    {
        "customer_id": "C999",

        "query": """
        Customer reported being charged twice.
        Customer transaction records are unavailable.
        """,

        "expected_memory": M3,
    },
]


# ============================================================
# Integration testing
# ============================================================

def test_retrieval_v2():

    retriever = EvidenceAwareRetriever()

    passed = 0

    failures = []

    for case in test_cases:

        customer_id = case["customer_id"]

        expected_memory = case["expected_memory"]

        case_errors = []

        print("\n" + "=" * 70)

        print("Customer:", customer_id)

        # ====================================================
        # Retrieve customer transactions
        # ====================================================

        transaction_response = get_customer_transactions(
            customer_id
        )

        # ====================================================
        # Automatically extract evidence
        # ====================================================

        features = extract_transaction_features(
            transaction_response
        )

        print("\nAutomatically extracted features:")

        print(features)

        # ====================================================
        # Retrieve episodic memories
        # ====================================================

        candidates, results = retriever.retrieve_with_evidence(
            query=case["query"],
            query_features=features,
        )

        candidates = list(candidates)

        results = list(results)

        print("\nAll candidates:")

        accepted_memory_ids = []

        # ====================================================
        # Candidate diagnostics
        # ====================================================

        for candidate in candidates:

            memory_id = str(candidate["memory_id"])

            similarity = candidate["similarity"]

            compatibility = candidate[
                "evidence_compatibility"
            ]

            final_score = candidate["final_score"]

            actual_acceptance = candidate["accepted"]

            # Independently verify the acceptance decision

            expected_decision = acceptance(
                similarity=similarity,
                compatibility=compatibility,
                final_score=final_score,
            )

            expected_acceptance = expected_decision[
                "accepted"
            ]

            minimum_similarity = expected_decision[
                "minimum_similarity"
            ]

            rejection_reasons = expected_decision[
                "rejection_reasons"
            ]

            print(
                f"\nMemory ID: {memory_id}"
            )

            print(
                f"Similarity: {similarity:.4f}"
            )

            print(
                f"Evidence: {compatibility:.4f}"
            )

            print(
                f"Final score: {final_score:.4f}"
            )

            print(
                f"Expected similarity threshold: "
                f"{minimum_similarity:.2f}"
            )

            print(
                f"Actual acceptance: {actual_acceptance}"
            )

            print(
                f"Expected scoring acceptance: "
                f"{expected_acceptance}"
            )

            print(
                f"Scoring rejection reasons: "
                f"{rejection_reasons}"
            )

            # Check for inconsistent acceptance logic

            if actual_acceptance != expected_acceptance:

                print(
                    "WARNING: ACCEPTANCE MISMATCH"
                )

                case_errors.append(
                    {
                        "issue": "ACCEPTANCE_MISMATCH",
                        "memory_id": memory_id,
                        "expected": expected_acceptance,
                        "actual": actual_acceptance,
                    }
                )

            if actual_acceptance:

                accepted_memory_ids.append(memory_id)

        # ====================================================
        # Display selected lessons
        # ====================================================

        print("\nSelected lessons:")

        if not results:

            print("No compatible memories.")

        for result in results:

            print(result["lesson"])

        # ====================================================
        # Validate expected memory
        # ====================================================

        print("\nExpected memory:")

        print(expected_memory)

        print("\nAccepted memories:")

        print(accepted_memory_ids)

        if accepted_memory_ids != [expected_memory]:

            case_errors.append(
                {
                    "issue": "INCORRECT_MEMORY_SELECTION",
                    "expected": [expected_memory],
                    "actual": accepted_memory_ids,
                }
            )

        # Validate number of selected lessons

        if len(results) != 1:

            case_errors.append(
                {
                    "issue": "INCORRECT_LESSON_COUNT",
                    "expected": 1,
                    "actual": len(results),
                }
            )

        elif not results[0].get("lesson"):

            case_errors.append(
                {
                    "issue": "EMPTY_LESSON",
                }
            )

        # Validate selected memory ID when available

        elif "memory_id" in results[0]:

            selected_memory = str(
                results[0]["memory_id"]
            )

            if selected_memory != expected_memory:

                case_errors.append(
                    {
                        "issue": "INCORRECT_RETURNED_MEMORY",
                        "expected": expected_memory,
                        "actual": selected_memory,
                    }
                )

        # ====================================================
        # Record scenario outcome
        # ====================================================

        if not case_errors:

            print("\nRESULT: PASS")

            passed += 1

        else:

            print("\nRESULT: FAIL")

            failures.append(
                {
                    "customer_id": customer_id,
                    "errors": case_errors,
                }
            )

    # ========================================================
    # Evaluation summary
    # ========================================================

    print("\n" + "=" * 70)

    print("INTEGRATION TEST SUMMARY")

    print("Total customers:", len(test_cases))

    print("Passed:", passed)

    print("Failed:", len(failures))

    print(
        f"Scenario pass rate: "
        f"{passed / len(test_cases):.2%}"
    )

    if failures:

        print("\nFailure details:")

        for failure in failures:

            print("\nCustomer:", failure["customer_id"])

            for error in failure["errors"]:

                print(error)

    assert not failures, (
        f"Retrieval integration failures: {failures}"
    )


# ============================================================
# Run integration tests
# ============================================================

if __name__ == "__main__":

    test_retrieval_v2()