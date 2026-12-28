import math


SIMILARITY_WEIGHT = 0.40
COMPATIBILITY_WEIGHT = 0.30
RELIABILITY_WEIGHT = 0.20
RECENCY_WEIGHT = 0.10

MINIMUM_SIMILARITY = 0.80

# Strong evidence agreement relaxes the similarity threshold.
HIGH_COMPATIBILITY = 0.95
RELAXED_MINIMUM_SIMILARITY = 0.75

MINIMUM_COMPATIBILITY = 0.70
MINIMUM_SCORE = 0.85


def minimum_similarity_for(compatibility: float) -> float:

    if compatibility >= HIGH_COMPATIBILITY:
        return RELAXED_MINIMUM_SIMILARITY

    return MINIMUM_SIMILARITY


def acceptance(
    similarity: float,
    compatibility: float,
    final_score: float,
) -> dict:

    minimum_similarity = minimum_similarity_for(compatibility)

    rejection_reasons = []

    if not all(
        math.isfinite(value)
        for value in (similarity, compatibility, final_score)
    ):
        rejection_reasons.append("invalid_input")

    else:

        if compatibility < MINIMUM_COMPATIBILITY:
            rejection_reasons.append("low_compatibility")

        if similarity < minimum_similarity:
            rejection_reasons.append("low_similarity")

        if final_score < MINIMUM_SCORE:
            rejection_reasons.append("low_score")

    return {
        "accepted": not rejection_reasons,
        "minimum_similarity": minimum_similarity,
        "rejection_reasons": rejection_reasons,
    }


def score_candidate(
    similarity: float,
    compatibility: float,
    reliability: float,
    recency: float,
) -> dict:

    score = (
        SIMILARITY_WEIGHT * similarity
        + COMPATIBILITY_WEIGHT * compatibility
        + RELIABILITY_WEIGHT * reliability
        + RECENCY_WEIGHT * recency
    )

    return {
        "similarity": similarity,
        "compatibility": compatibility,
        "reliability": reliability,
        "recency": recency,
        "score": score,
        **acceptance(
            similarity=similarity,
            compatibility=compatibility,
            final_score=score,
        ),
    }
