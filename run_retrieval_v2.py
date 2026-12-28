from memory.retriever_v2 import EvidenceAwareRetriever

from memory.feature_extractor import (
    extract_transaction_features
)

from complaint_system.tools import (
    get_customer_transactions
)


retriever = EvidenceAwareRetriever()


test_cases = [

    {
        "customer_id": "C001",

        "query": """
        Customer reported a duplicate card payment.
        Two settled transactions were identified.
        The payment references are identical.
        """
    },

    {
        "customer_id": "C002",

        "query": """
        Customer reported a duplicate card payment.
        Only one settled payment was retrieved.
        No second transaction was identified.
        """
    },

    {
        "customer_id": "C999",

        "query": """
        Customer reported being charged twice.
        Customer transaction records are unavailable.
        """
    }
]


for case in test_cases:

    customer_id = case["customer_id"]

    print("\n" + "=" * 70)

    print("Customer:", customer_id)

    transaction_response = get_customer_transactions(
        customer_id
    )

    features = extract_transaction_features(
        transaction_response
    )

    print("\nAutomatically extracted features:")

    print(features)

    candidates, results = retriever.retrieve_with_evidence(
        query=case["query"],
        query_features=features
    )

    print("\nAll candidates:")

    for candidate in candidates:

        print(
            f"{candidate['memory_id']} | "
            f"Similarity: {candidate['similarity']:.4f} | "
            f"Evidence: {candidate['evidence_compatibility']:.4f} | "
            f"Score: {candidate['final_score']:.4f} | "
            f"Accepted: {candidate['accepted']}"
        )

    print("\nSelected lessons:")

    if not results:

        print("No compatible memories.")

    for result in results:

        print(result["lesson"])