from dataclasses import dataclass


@dataclass
class RankingConfig:

    similarity_weight: float = 0.60
    reliability_weight: float = 0.25
    recency_weight: float = 0.15

    half_life_days: int = 180

    minimum_similarity: float = 0.80
    minimum_score: float = 0.85

    candidate_k: int = 20
    final_k: int = 3


class MultiFactorReranker:

    def __init__(self, config=None):

        self.config = config or RankingConfig()

        weights = [
            self.config.similarity_weight,
            self.config.reliability_weight,
            self.config.recency_weight
        ]

        if any(weight < 0 for weight in weights):
            raise ValueError("Weights cannot be negative")

        if abs(sum(weights) - 1.0) > 1e-8:
            raise ValueError("Weights must sum to one")

        if self.config.half_life_days <= 0:
            raise ValueError("Half-life must be positive")

    def calculate_recency(self, age_days):

        if age_days < 0:
            raise ValueError("Age cannot be negative")

        return 2 ** (
            -age_days / self.config.half_life_days
        )

    def calculate_reliability(
        self,
        successes,
        total,
        alpha=1,
        beta=1
    ):

        if not 0 <= successes <= total:
            raise ValueError("Invalid outcome counts")

        if alpha <= 0 or beta <= 0:
            raise ValueError("Invalid prior")

        return (
            (successes + alpha)
            / (total + alpha + beta)
        )

    def calculate_score(
        self,
        similarity,
        reliability,
        age_days
    ):

        if not -1 <= similarity <= 1:
            raise ValueError("Invalid similarity")

        if not 0 <= reliability <= 1:
            raise ValueError("Invalid reliability")

        recency = self.calculate_recency(age_days)

        score = (
            self.config.similarity_weight * similarity
            + self.config.reliability_weight * reliability
            + self.config.recency_weight * recency
        )

        return {
            "similarity": similarity,
            "reliability": reliability,
            "recency": recency,
            "final_score": score
        }

    def rerank(self, candidates):

        candidates = sorted(
            candidates,
            key=lambda item: item["similarity"],
            reverse=True
        )[:self.config.candidate_k]

        results = []

        for candidate in candidates:

            scores = self.calculate_score(
                similarity=candidate["similarity"],
                reliability=candidate["reliability"],
                age_days=candidate["age_days"]
            )

            if (
                scores["similarity"]
                >= self.config.minimum_similarity

                and scores["final_score"]
                >= self.config.minimum_score
            ):

                results.append({
                    **candidate,
                    **scores
                })

        results.sort(
            key=lambda item: item["final_score"],
            reverse=True
        )

        return results[:self.config.final_k]