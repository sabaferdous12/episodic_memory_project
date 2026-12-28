from memory.evidence import evidence_compatibility


memories = {

    "M1": {
        "evidence_available": True,
        "transaction_count": 2,
        "settled_count": 2,
        "pending_present": False,
        "matching_reference": True
    },

    "M2": {
        "evidence_available": True,
        "transaction_count": 1,
        "settled_count": 1,
        "pending_present": False
    },

    "M3": {
        "evidence_available": False
    }
}


test_cases = [

    {
        "name": "Matching duplicate evidence",

        "features": {
            "evidence_available": True,
            "transaction_count": 2,
            "settled_count": 2,
            "pending_present": False,
            "matching_reference": True
        },

        "similarities": {
            "M1": 0.8530,
            "M2": 0.8189,
            "M3": 0.7945
        }
    },

    {
        "name": "Missing customer evidence",

        "features": {
            "evidence_available": False
        },

        "similarities": {
            "M1": 0.8051,
            "M2": 0.8137,
            "M3": 0.8074
        }
    },

    {
        "name": "Single transaction",

        "features": {
            "evidence_available": True,
            "transaction_count": 1,
            "settled_count": 1,
            "pending_present": False
        },

        "similarities": {
            "M1": 0.8252,
            "M2": 0.8406,
            "M3": 0.7963
        }
    },

    {
        "name": "Pending transaction",

        "features": {
            "evidence_available": True,
            "transaction_count": 2,
            "settled_count": 1,
            "pending_present": True
        },

        "similarities": {
            "M1": 0.7950,
            "M2": 0.8002,
            "M3": 0.7592
        }
    },

    {
        "name": "Unrelated mortgage complaint",

        "features": {},

        "similarities": {
            "M1": 0.6279,
            "M2": 0.6283,
            "M3": 0.6368
        }
    }
]


for case in test_cases:

    print("\n" + "=" * 60)

    print("TEST:", case["name"])

    results = []

    for memory_id, similarity in case[
        "similarities"
    ].items():

        compatibility = evidence_compatibility(
            case["features"],
            memories[memory_id]
        )

        reliability = 0.90

        recency = 0.9997

        final_score = (
            0.40 * similarity
            + 0.30 * compatibility
            + 0.20 * reliability
            + 0.10 * recency
        )

        accepted = (
            similarity >= 0.80
            and final_score >= 0.85
        )

        results.append({
            "memory": memory_id,
            "similarity": similarity,
            "compatibility": compatibility,
            "score": final_score,
            "accepted": accepted
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    for result in results:

        print(
            f"{result['memory']} | "
            f"Similarity: {result['similarity']:.4f} | "
            f"Evidence: {result['compatibility']:.4f} | "
            f"Score: {result['score']:.4f} | "
            f"Accepted: {result['accepted']}"
        )