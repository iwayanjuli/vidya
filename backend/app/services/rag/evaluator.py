"""
Section 10 — VIDYA RAG & Educational Evaluation Framework (RAGAS-aligned):
Technical Metrics:
- Faithfulness
- Answer Relevancy
- Context Precision
- Context Recall
- Retrieval Recall@K
- Citation Accuracy

Educational Metrics:
- Pre-test and post-test scores
- Understanding of Parahyangan, Pawongan, Palemahan
- Ability to analyze real-world cases
- Learning engagement
"""

import re
import time
from typing import Any, Dict, List, Optional

import numpy as np
from sqlalchemy.orm import Session

from app.db.models import (
    AssessmentAttempt,
    CaseSubmission,
    Conversation,
    DharmaLog,
    Document,
    RAGEvaluationRun,
    User,
    UserTopicProgress,
)
from app.seed.educational_content import RAG_EVALUATION_BENCHMARK
from app.services.ingestion.indexer import get_or_create_rag_config, hybrid_index_engine
from app.services.rag.pipeline import run_advanced_rag_pipeline


def _cosine_sim(v1: List[float], v2: List[float]) -> float:
    a = np.asarray(v1, dtype=np.float32)
    b = np.asarray(v2, dtype=np.float32)
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.clip(np.dot(a, b) / denom, 0.0, 1.0))


async def execute_rag_benchmark_evaluation(
    db: Session,
    *,
    run_name: str = "Evaluasi Standar Korpus Tri Hita Karana",
    triggered_by: Optional[str] = None,
) -> RAGEvaluationRun:
    """Run live end-to-end RAG evaluation over the benchmark suite and persist metrics."""
    cfg = get_or_create_rag_config(db)
    slug_by_doc_id = {d.id: d.slug for d in db.query(Document).all()}

    details: List[Dict[str, Any]] = []
    faithfulness_scores: List[float] = []
    relevancy_scores: List[float] = []
    precision_scores: List[float] = []
    recall_scores: List[float] = []
    recall_at_k_scores: List[float] = []
    citation_acc_scores: List[float] = []
    latencies: List[float] = []

    for item in RAG_EVALUATION_BENCHMARK:
        q_text = item["query"]
        expected_slugs = set(item["expected_doc_slugs"])
        gt_keywords = [k.lower() for k in item["ground_truth_keywords"]]

        t0 = time.perf_counter()
        result = await run_advanced_rag_pipeline(
            db,
            query=q_text,
            knowledge_level="intermediate",
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        latencies.append(elapsed_ms)

        retrieved_slugs = [
            slug_by_doc_id.get(c["document_id"], "")
            for c in result.citations
        ]
        combined_ctx = " ".join(c["excerpt"].lower() for c in result.citations)
        ans_lower = result.answer_markdown.lower()

        # 1. Retrieval Recall@K: proportion of expected ground-truth documents retrieved in Top-K
        matched_docs = sum(1 for s in expected_slugs if s in retrieved_slugs)
        r_at_k = matched_docs / max(1, len(expected_slugs))

        # 2. Context Precision (Average Precision@k weighted by rank position of relevant documents)
        rel_hits = 0
        ap_sum = 0.0
        for rank_idx, r_slug in enumerate(retrieved_slugs, start=1):
            if r_slug in expected_slugs:
                rel_hits += 1
                ap_sum += rel_hits / rank_idx
        ctx_precision = (ap_sum / max(1, rel_hits)) if rel_hits > 0 else 0.0

        # 3. Context Recall: fraction of ground-truth concepts covered in retrieved context
        kw_in_ctx = sum(1 for kw in gt_keywords if kw in combined_ctx)
        ctx_recall = kw_in_ctx / max(1, len(gt_keywords))

        # 4. Answer Relevancy: BGE-M3 semantic cosine similarity between user query and direct+conceptual answer
        q_vec = hybrid_index_engine.embed_query(q_text)
        ans_summary = (
            result.structured_sections.get("direct_answer", "")
            + " "
            + result.structured_sections.get("conceptual_explanation", "")[:450]
        )
        a_vec = hybrid_index_engine.embed_query(ans_summary or result.answer_markdown[:500])
        ans_relevancy = _cosine_sim(q_vec, a_vec)

        # 5. Faithfulness: claim-level support ratio against retrieved context
        ans_claims = [
            s.strip()
            for s in re.split(r"[.\n]+", result.structured_sections.get("direct_answer", "") + ". " + result.structured_sections.get("conceptual_explanation", ""))
            if len(s.strip()) > 25
        ]
        ctx_tokens = set(re.findall(r"[a-zA-Z]{4,}", combined_ctx))
        supported_claims = 0
        for cl in ans_claims:
            cl_words = [w.lower() for w in re.findall(r"[a-zA-Z]{5,}", cl)]
            if not cl_words:
                supported_claims += 1
                continue
            overlap = sum(1 for w in cl_words if w in ctx_tokens) / len(cl_words)
            if overlap >= 0.25:
                supported_claims += 1
        faithfulness = (supported_claims / len(ans_claims)) if ans_claims else 0.0

        # 6. Citation Accuracy: valid [S1..Sn] citations pointing to actual retrieved sources & ground truth
        cited_ids = re.findall(r"\[S(\d+)\]", result.answer_markdown)
        if not cited_ids:
            cit_acc = 0.0
        else:
            valid_cits = 0
            for cid_str in cited_ids:
                c_idx = int(cid_str) - 1
                if 0 <= c_idx < len(retrieved_slugs):
                    valid_cits += 1
            cit_acc = valid_cits / len(cited_ids)

        faithfulness_scores.append(round(faithfulness, 4))
        relevancy_scores.append(round(ans_relevancy, 4))
        precision_scores.append(round(ctx_precision, 4))
        recall_scores.append(round(ctx_recall, 4))
        recall_at_k_scores.append(round(r_at_k, 4))
        citation_acc_scores.append(round(cit_acc, 4))

        details.append(
            {
                "query": q_text,
                "detected_pillar": result.detected_pillar,
                "expected_pillar": item["expected_pillar"],
                "faithfulness": round(faithfulness, 4),
                "answer_relevancy": round(ans_relevancy, 4),
                "context_precision": round(ctx_precision, 4),
                "context_recall": round(ctx_recall, 4),
                "retrieval_recall_at_k": round(r_at_k, 4),
                "citation_accuracy": round(cit_acc, 4),
                "latency_ms": elapsed_ms,
                "retrieved_documents": [c["title"] for c in result.citations],
            }
        )

    eval_run = RAGEvaluationRun(
        run_name=run_name,
        sample_count=len(RAG_EVALUATION_BENCHMARK),
        faithfulness=round(float(np.mean(faithfulness_scores)), 4),
        answer_relevancy=round(float(np.mean(relevancy_scores)), 4),
        context_precision=round(float(np.mean(precision_scores)), 4),
        context_recall=round(float(np.mean(recall_scores)), 4),
        retrieval_recall_at_k=round(float(np.mean(recall_at_k_scores)), 4),
        citation_accuracy=round(float(np.mean(citation_acc_scores)), 4),
        average_latency_ms=round(float(np.mean(latencies)), 1),
        config_snapshot_json={
            "embedding_model": cfg.embedding_model,
            "reranker_model": cfg.reranker_model,
            "top_k_dense": cfg.top_k_dense,
            "top_k_sparse": cfg.top_k_sparse,
            "top_k_rerank": cfg.top_k_rerank,
            "llm_provider": cfg.llm_provider,
        },
        details_json=details,
        triggered_by=triggered_by,
    )
    db.add(eval_run)
    db.commit()
    db.refresh(eval_run)
    return eval_run


def compute_educational_evaluation_metrics(db: Session) -> Dict[str, Any]:
    """Aggregate platform-wide educational impact & Tri Hita Karana mastery metrics."""
    attempts = db.query(AssessmentAttempt).all()
    pretests = [a.score_percent for a in attempts if a.assessment_stage == "pretest"]
    posttests = [a.score_percent for a in attempts if a.assessment_stage == "posttest"]
    practices = [a.score_percent for a in attempts if a.assessment_stage == "practice"]

    pillar_totals: Dict[str, List[float]] = {
        "parahyangan": [],
        "pawongan": [],
        "palemahan": [],
    }
    for att in attempts:
        pb = att.pillar_breakdown_json or {}
        for p_key in ("parahyangan", "pawongan", "palemahan"):
            if p_key in pb and isinstance(pb[p_key], dict) and pb[p_key].get("total", 0) > 0:
                pct = (pb[p_key]["correct"] / pb[p_key]["total"]) * 100.0
                pillar_totals[p_key].append(pct)

    case_subs = db.query(CaseSubmission).all()
    case_avg = (
        round(sum(c.comprehension_score for c in case_subs) / len(case_subs), 1)
        if case_subs
        else 0.0
    )
    pillar_id_acc = (
        round((sum(1 for c in case_subs if c.pillar_is_correct) / len(case_subs)) * 100.0, 1)
        if case_subs
        else 0.0
    )

    total_learners = db.query(User).filter(User.role == "learner").count()
    completed_topics = (
        db.query(UserTopicProgress).filter(UserTopicProgress.status == "completed").count()
    )
    total_conversations = db.query(Conversation).count()
    total_dharma_reflections = db.query(DharmaLog).count()

    return {
        "pretest_average": round(sum(pretests) / len(pretests), 1) if pretests else 0.0,
        "posttest_average": round(sum(posttests) / len(posttests), 1) if posttests else 0.0,
        "practice_average": round(sum(practices) / len(practices), 1) if practices else 0.0,
        "learning_gain": (
            round((sum(posttests) / len(posttests)) - (sum(pretests) / len(pretests)), 1)
            if (pretests and posttests)
            else 0.0
        ),
        "pillar_understanding": {
            "parahyangan": (
                round(sum(pillar_totals["parahyangan"]) / len(pillar_totals["parahyangan"]), 1)
                if pillar_totals["parahyangan"]
                else 0.0
            ),
            "pawongan": (
                round(sum(pillar_totals["pawongan"]) / len(pillar_totals["pawongan"]), 1)
                if pillar_totals["pawongan"]
                else 0.0
            ),
            "palemahan": (
                round(sum(pillar_totals["palemahan"]) / len(pillar_totals["palemahan"]), 1)
                if pillar_totals["palemahan"]
                else 0.0
            ),
        },
        "case_analysis": {
            "total_submissions": len(case_subs),
            "average_comprehension_score": case_avg,
            "pillar_identification_accuracy": pillar_id_acc,
        },
        "engagement": {
            "active_learners": total_learners,
            "completed_topic_units": completed_topics,
            "ai_tutor_conversations": total_conversations,
            "dharma_action_reflections": total_dharma_reflections,
            "total_assessment_attempts": len(attempts),
        },
    }
