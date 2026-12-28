from memory.reranker import MultiFactorReranker


reranker = MultiFactorReranker()


candidates = [

    {
        "memory_id": "M002",
        "similarity": 0.95,
        "reliability": 0.70,
        "age_days": 180
    },

    {
        "memory_id": "M003",
        "similarity": 0.93,
        "reliability": 0.99,
        "age_days": 10
    },

    {
        "memory_id": "M004",
        "similarity": 0.90,
        "reliability": 0.95,
        "age_days": 20
    },

    {
        "memory_id": "M005",
        "similarity": 0.88,
        "reliability": 0.85,
        "age_days": 60
    }
]


results = reranker.rerank(candidates)


for rank, result in enumerate(results, start=1):

    print("\n----------------------")

    print("Rank:", rank)

    print("Memory:", result["memory_id"])

    print("Similarity:", result["similarity"])

    print("Reliability:", result["reliability"])

    print("Recency:", round(result["recency"], 4))

    print("Final score:", round(result["final_score"], 4))


assert [
    item["memory_id"] for item in results
] == ["M003", "M004", "M005"]


print("\nReranking test passed.")