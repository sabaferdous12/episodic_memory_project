def evidence_compatibility(
    query_features: dict,
    memory_features: dict
) -> float:

    feature_weights = {
        "evidence_available": 0.30,
        "transaction_count": 0.20,
        "settled_count": 0.15,
        "pending_present": 0.15,
        "matching_reference": 0.20
    }

    matched_weight = 0.0
    total_weight = 0.0

    for feature, weight in feature_weights.items():

        query_value = query_features.get(feature)

        memory_value = memory_features.get(feature)

        if query_value is None:
            continue

        total_weight += weight

        if memory_value is None:
            continue

        if query_value == memory_value:
            matched_weight += weight

    if total_weight == 0:
        return 0.0

    return matched_weight / total_weight