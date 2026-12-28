from memory.retriever import EpisodicMemoryRetriever


retriever = EpisodicMemoryRetriever()


test_cases = [

    {
        "name": "Matching duplicate evidence",

        "query": """
        Customer reported a duplicate card payment.
        Two settled transactions were identified.
        The payment references are identical.
        """
    },

    {
        "name": "Missing customer evidence",

        "query": """
        Customer reported being charged twice.
        Transaction records could not be retrieved.
        Customer evidence is unavailable.
        """
    },

    {
        "name": "Single transaction",

        "query": """
        Customer reported a duplicate card payment.
        Only one settled payment was retrieved.
        No second transaction was identified.
        """
    },

    {
        "name": "Pending transaction",

        "query": """
        Customer reported a duplicate payment.
        One transaction is settled.
        The second transaction is pending.
        """
    },

    {
        "name": "Unrelated complaint",

        "query": """
        Customer is unhappy about a mortgage
        interest rate increase.
        """
    }
]


for test in test_cases:

    print("\n" + "=" * 70)

    print("TEST:", test["name"])

    candidates, results = retriever.retrieve(
        query=test["query"]
    )

    print("\nRAW SIMILARITY RESULTS")

    for candidate in candidates:

        print(
            candidate["memory_id"],
            round(candidate["similarity"], 4)
        )

    print("\nRERANKED RESULTS")

    if not results:

        print("No suitable memories retrieved.")

    for rank, result in enumerate(results, start=1):

        print("\nRank:", rank)

        print("Memory ID:", result["memory_id"])

        print(
            "Similarity:",
            round(result["similarity"], 4)
        )

        print(
            "Reliability:",
            result["reliability"]
        )

        print(
            "Recency:",
            round(result["recency"], 4)
        )

        print(
            "Final score:",
            round(result["final_score"], 4)
        )

        print("Lesson:", result["lesson"])