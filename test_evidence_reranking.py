from memory.evidence import evidence_compatibility

from memory.scoring import score_candidate


# ============================================================
# Historical memory features
# ============================================================

memories = {

    "M1": {
        "evidence_available": True,
        "transaction_count": 2,
        "settled_count": 2,
        "pending_present": False,
        "matching_reference": True,
    },

    "M2": {
        "evidence_available": True,
        "transaction_count": 1,
        "settled_count": 1,
        "pending_present": False,
    },

    "M3": {
        "evidence_available": False,
    },
}


# ============================================================
# Test scenarios
# ============================================================

test_cases = [

    {
        "name": "Matching duplicate evidence",

        "features": {
            "evidence_available": True,
            "transaction_count": 2,
            "settled_count": 2,
            "pending_present": False,
            "matching_reference": True,
        },

        "similarities": {
            "M1": 0.8530,
            "M2": 0.8189,
            "M3": 0.7945,
        },

        "expected": ["M1"],
    },

    {
        "name": "Missing customer evidence",

        "features": {
            "evidence_available": False,
        },

        "similarities": {
            "M1": 0.8051,
            "M2": 0.8137,
            "M3": 0.8074,
        },

        "expected": ["M3"],
    },

    {
        "name": "Single transaction",

        "features": {
            "evidence_available": True,
            "transaction_count": 1,
            "settled_count": 1,
            "pending_present": False,
        },

        "similarities": {
            "M1": 0.8252,
            "M2": 0.8406,
            "M3": 0.7963,
        },

        "expected": ["M2"],
    },

    {
        "name": "Pending transaction",

        "features": {
            "evidence_available": True,
            "transaction_count": 2,
            "settled_count": 1,
            "pending_present": True,
        },

        "similarities": {
            "M1": 0.7950,
            "M2": 0.8002,
            "M3": 0.7592,
        },

        "expected": [],
    },

    {
        "name": "Unrelated mortgage complaint",

        "features": {},

        "similarities": {
            "M1": 0.6279,
            "M2": 0.6283,
            "M3": 0.6368,
        },

        "expected": [],
    },

    {
        "name": "C999 - Adaptive threshold regression",

        "features": {
            "evidence_available": False,
        },

        "similarities": {
            "M1": 0.8014,
            "M2": 0.8077,
            "M3": 0.7936,
        },

        "expected": ["M3"],
    },
]


# ============================================================
# Threshold boundary tests
# ============================================================

def test_thresholds():

    threshold_cases = [

        # Similarity, compatibility, expected acceptance

        (0.7936, 1.0000, True),
        (0.7500, 0.9500, True),
        (0.7499, 1.0000, False),
        (0.7936, 0.9499, False),
        (0.8000, 0.9000, True),
        (1.0000, 0.6900, False),
        (0.8000, 0.7000, False),
        (float("nan"), 1.0000, False),
    ]

    print("\n" + "=" * 70)

    print("THRESHOLD BOUNDARY TESTS")

    for similarity, compatibility, expected in threshold_cases:

        result = score_candidate(
            similarity=similarity,
            compatibility=compatibility,
            reliability=0.90,
            recency=0.9997,
        )

        print(
            f"Similarity: {similarity:.4f} | "
            f"Evidence: {compatibility:.4f} | "
            f"Expected: {expected} | "
            f"Actual: {result['accepted']}"
        )

        assert result["accepted"] == expected, (
            f"Threshold test failed: {result}"
        )

    print("\nAll threshold boundary tests passed.")


# ============================================================
# Evidence-aware reranking tests
# ============================================================

def test_evidence_reranking():

    passed = 0

    failures = []

    for case in test_cases:

        print("\n" + "=" * 70)

        print("TEST:", case["name"])

        results = []

        for memory_id, similarity in case[
            "similarities"
        ].items():

            compatibility = evidence_compatibility(
                case["features"],
                memories[memory_id],
            )

            result = score_candidate(
                similarity=similarity,
                compatibility=compatibility,
                reliability=0.90,
                recency=0.9997,
            )

            result["memory"] = memory_id

            results.append(result)

        # Rank candidates

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        # Display candidate diagnostics

        for result in results:

            print(
                f"{result['memory']} | "
                f"Similarity: {result['similarity']:.4f} | "
                f"Evidence: {result['compatibility']:.4f} | "
                f"Score: {result['score']:.4f} | "
                f"Threshold: "
                f"{result['minimum_similarity']:.2f} | "
                f"Accepted: {result['accepted']} | "
                f"Reasons: {result['rejection_reasons']}"
            )

        # Select accepted memories

        selected = [
            result["memory"]
            for result in results
            if result["accepted"]
        ]

        expected = case["expected"]

        print("\nExpected:", expected)

        print("Selected:", selected)

        # Validate result

        if selected == expected:

            print("RESULT: PASS")

            passed += 1

        else:

            print("RESULT: FAIL")

            failures.append(
                {
                    "scenario": case["name"],
                    "expected": expected,
                    "actual": selected,
                }
            )

    # ========================================================
    # Evaluation summary
    # ========================================================

    print("\n" + "=" * 70)

    print("EVALUATION SUMMARY")

    print("Total scenarios:", len(test_cases))

    print("Passed:", passed)

    print("Failed:", len(failures))

    print(
        f"Scenario pass rate: "
        f"{passed / len(test_cases):.2%}"
    )

    if failures:

        print("\nFailed scenarios:")

        for failure in failures:

            print(failure)

    assert not failures, (
        f"Evidence reranking failures: {failures}"
    )


# ============================================================
# Run tests
# ============================================================

if __name__ == "__main__":

    # test_thresholds()  # Uncomment if test_thresholds is defined
    # test_evidence_reranking()  # Uncomment if you want to run it twice
    test_evidence_reranking()