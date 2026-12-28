from .retriever import EpisodicMemoryRetriever

from .evidence import evidence_compatibility

from .scoring import score_candidate


class EvidenceAwareRetriever(EpisodicMemoryRetriever):

    def retrieve_with_evidence(
        self,
        query,
        query_features,
        category="duplicate_payment",
        policy_version="1.0"
    ):

        if not query_features:
            return [], []

        candidates, _ = super().retrieve(
            query=query,
            category=category,
            policy_version=policy_version
        )

        memories = {

            memory.memory_id: memory

            for memory in self.store.get_active_memories()

            if memory.outcome == "verified_success"
        }

        scored_candidates = []

        for candidate in candidates:

            memory = memories.get(
                candidate["memory_id"]
            )

            if memory is None:
                continue

            compatibility = evidence_compatibility(
                query_features,
                memory.evidence_features
            )

            recency = self.reranker.calculate_recency(
                candidate["age_days"]
            )

            scored = score_candidate(
                similarity=candidate["similarity"],
                compatibility=compatibility,
                reliability=candidate["reliability"],
                recency=recency
            )

            scored_candidates.append({

                **candidate,

                "evidence_compatibility": compatibility,

                "recency": recency,

                "final_score": scored["score"],

                "minimum_similarity": scored["minimum_similarity"],

                "rejection_reasons": scored["rejection_reasons"],

                "accepted": scored["accepted"]
            })

        scored_candidates.sort(
            key=lambda item: item["final_score"],
            reverse=True
        )

        selected = [

            candidate

            for candidate in scored_candidates

            if candidate["accepted"]

        ][:self.reranker.config.final_k]

        return scored_candidates, selected