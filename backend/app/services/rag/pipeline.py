"""
End-to-End 12-Stage Advanced RAG Pipeline Orchestrator:
USER QUERY -> QUERY UNDERSTANDING -> QUERY CLASSIFICATION -> QUERY EXPANSION & REFORMULATION ->
HYBRID RETRIEVAL -> RERANKING -> CONTEXTUAL COMPRESSION -> CONTEXTUAL INTEGRATION ->
GROUNDED LLM GENERATION -> ANSWER VALIDATION (with bounded retrieval retry) ->
CITATION GENERATION -> FINAL RESPONSE
"""

from dataclasses import dataclass
import re
import time
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.services.ingestion.indexer import get_or_create_rag_config
from app.services.rag.generator_validator import (
    ValidationReport,
    build_abstention_response,
    build_integrated_context_prompt,
    build_suggested_questions,
    parse_sections_from_markdown,
    synthesize_extractive_grounded_answer,
    validate_generated_answer,
)
from app.services.rag.hybrid_retriever import RetrievedPassage, execute_hybrid_retrieval
from app.services.rag.llm_provider import llm_provider_service
from app.services.rag.query_understanding import analyze_and_expand_query


@dataclass
class RAGPipelineOutput:
    answer_markdown: str
    structured_sections: Dict[str, str]
    detected_pillar: str
    detected_topic: str
    detected_intent: str
    knowledge_level: str
    abstained: bool
    citations: List[Dict[str, Any]]
    suggested_questions: List[str]
    rag_trace: Dict[str, Any]


async def run_advanced_rag_pipeline(
    db: Session,
    *,
    query: str,
    knowledge_level: str = "intermediate",
    recent_history: Optional[List[Dict[str, str]]] = None,
    pillar_filter: Optional[str] = None,
) -> RAGPipelineOutput:
    t0 = time.perf_counter()
    cfg = get_or_create_rag_config(db)

    # Stages 1–3: Query Understanding, Classification & Expansion
    analysis = analyze_and_expand_query(
        query=query,
        recent_history=recent_history,
        enable_expansion=cfg.enable_query_expansion,
        pillar_override=pillar_filter,
    )

    active_pillar_filter = pillar_filter or (
        analysis.pillar if analysis.pillar in ("parahyangan", "pawongan", "palemahan") else None
    )

    retry_count = 0
    max_retries = cfg.max_retry_loops
    passages: List[RetrievedPassage] = []
    retrieval_diag: Dict[str, Any] = {}

    # Stages 4–6: Hybrid Retrieval (BGE-M3 + BM25 + RRF), Reranking & Compression with bounded retry
    while True:
        passages, retrieval_diag = execute_hybrid_retrieval(
            db,
            resolved_query=analysis.resolved_query,
            dense_query=analysis.dense_search_query,
            sparse_query=analysis.sparse_search_query,
            pillar_filter=active_pillar_filter,
            top_k_dense=cfg.top_k_dense + (retry_count * 4),
            top_k_sparse=cfg.top_k_sparse + (retry_count * 4),
            rrf_k=cfg.rrf_k,
            top_k_rerank=cfg.top_k_rerank,
            relevance_threshold=cfg.relevance_threshold,
            enable_reranking=cfg.enable_reranking,
            enable_compression=cfg.enable_contextual_compression,
            strict_verified_only=cfg.strict_verified_only,
            reranker_model=cfg.reranker_model,
        )

        # Retry with broadened scope (removing strict pillar filter) if initial retrieval was empty/weak
        if (not passages or passages[0].rerank_score < max(cfg.relevance_threshold, 0.20)) and retry_count < max_retries:
            retry_count += 1
            active_pillar_filter = None
            continue
        break

    # Check minimum religious-governance grounding threshold:
    # Compute alphabetic content-word overlap between user query and top retrieved passages
    query_alpha_words = [
        w
        for w in re.findall(r"[a-zA-Z]{4,}", analysis.original_query.lower())
        if w not in {
            "bagaimana", "mengapa", "apakah", "jelaskan", "sebutkan", "dalam",
            "untuk", "dengan", "pada", "dari", "yang", "adalah", "cara", "kaitannya",
        }
    ]
    top_corpus_text = " ".join(
        f"{p.title} {p.raw_content}".lower() for p in passages[:2]
    )
    alpha_matches = sum(1 for w in query_alpha_words if w in top_corpus_text)
    lexical_hit_ratio = (alpha_matches / len(query_alpha_words)) if query_alpha_words else 1.0

    top_has_no_domain_grounding = (
        bool(passages)
        and lexical_hit_ratio == 0.0
        and not analysis.entities
        and passages[0].dense_score < 0.60
    )
    if (
        not passages
        or passages[0].rerank_score < max(cfg.relevance_threshold, 0.24)
        or top_has_no_domain_grounding
    ):
        abstain_md, abstain_sections = build_abstention_response(analysis)
        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        return RAGPipelineOutput(
            answer_markdown=abstain_md,
            structured_sections=abstain_sections,
            detected_pillar=analysis.pillar,
            detected_topic=analysis.topic,
            detected_intent=analysis.intent,
            knowledge_level=knowledge_level,
            abstained=True,
            citations=[],
            suggested_questions=build_suggested_questions(analysis.pillar, []),
            rag_trace={
                "pipeline_stages": [
                    "query_understanding",
                    "query_classification",
                    "query_expansion",
                    "hybrid_retrieval_rrf",
                    "cross_encoder_reranking",
                    "abstention_guard",
                ],
                "resolved_query": analysis.resolved_query,
                "expanded_terms": analysis.expanded_terms,
                "entities": analysis.entities,
                "retrieval": retrieval_diag,
                "retry_attempts": retry_count,
                "provider_mode": "abstention_governance",
                "validation": {"is_valid": True, "reason": "Abstained due to insufficient verified evidence."},
                "latency_ms": latency_ms,
            },
        )

    # Stages 7–8: Contextual Integration & Grounded Generation
    sys_prompt, usr_prompt = build_integrated_context_prompt(
        analysis=analysis,
        passages=passages,
        recent_history=recent_history,
        knowledge_level=knowledge_level,
    )

    llm_text, active_provider = await llm_provider_service.generate(
        system_prompt=sys_prompt,
        user_prompt=usr_prompt,
        provider_override=cfg.llm_provider,
        model_override=cfg.llm_model,
        temperature=cfg.temperature,
    )

    if llm_text and active_provider != "extractive":
        answer_md = llm_text
        sections = parse_sections_from_markdown(answer_md, passages)
    else:
        answer_md, sections = synthesize_extractive_grounded_answer(
            analysis=analysis,
            passages=passages,
            knowledge_level=knowledge_level,
        )
        active_provider = "extractive_grounded"

    # Stages 9–10: Post-Generation Answer & Citation Validation
    validation: ValidationReport
    if cfg.enable_answer_validation:
        validation = validate_generated_answer(answer_md, passages)
        if not validation.is_valid:
            # If external LLM hallucinated an unsupported sloka or invalid citation, fall back safely
            # to strict extractive grounded synthesis and re-validate!
            if active_provider != "extractive_grounded":
                answer_md, sections = synthesize_extractive_grounded_answer(
                    analysis=analysis,
                    passages=passages,
                    knowledge_level=knowledge_level,
                )
                active_provider = f"{active_provider}->validated_extractive_fallback"
                validation = validate_generated_answer(answer_md, passages)

            if not validation.is_valid:
                abstain_md, abstain_sections = build_abstention_response(analysis)
                latency_ms = round((time.perf_counter() - t0) * 1000, 1)
                return RAGPipelineOutput(
                    answer_markdown=abstain_md,
                    structured_sections=abstain_sections,
                    detected_pillar=analysis.pillar,
                    detected_topic=analysis.topic,
                    detected_intent=analysis.intent,
                    knowledge_level=knowledge_level,
                    abstained=True,
                    citations=[],
                    suggested_questions=build_suggested_questions(analysis.pillar, passages),
                    rag_trace={
                        "resolved_query": analysis.resolved_query,
                        "expanded_terms": analysis.expanded_terms,
                        "retrieval": retrieval_diag,
                        "retry_attempts": retry_count,
                        "provider_mode": "validation_fallback_abstention",
                        "validation": {
                            "is_valid": False,
                            "reason": validation.reason,
                            "grounding_ratio": validation.grounding_ratio,
                        },
                        "latency_ms": latency_ms,
                    },
                )
    else:
        validation = ValidationReport(
            is_valid=True,
            grounding_ratio=1.0,
            valid_citation_refs=[f"S{i}" for i in range(1, len(passages) + 1)],
            unsupported_scripture_detected=False,
            reason="Validation bypassed by configuration.",
        )

    # Stages 11–12: Citation Generation & Final Structured Response
    citations_out: List[Dict[str, Any]] = []
    for idx, p in enumerate(passages, start=1):
        citations_out.append(
            {
                "ref_id": f"S{idx}",
                "document_id": p.document_id,
                "title": p.title,
                "author": p.author,
                "category": p.category,
                "pillar": p.pillar,
                "source_type": p.source_type,
                "verification_status": p.verification_status,
                "is_local_customary": p.is_local_customary,
                "page_number": p.page_number,
                "section_title": p.section_title,
                "excerpt": p.compressed_content[:420],
                "relevance_score": p.rerank_score,
            }
        )

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    rag_trace = {
        "pipeline_stages": [
            "1_query_understanding",
            "2_query_classification",
            "3_query_expansion",
            "4_hybrid_retrieval_rrf",
            "5_cross_encoder_reranking",
            "6_contextual_compression",
            "7_contextual_integration",
            "8_grounded_generation",
            "9_answer_validation",
            "10_citation_generation",
        ],
        "original_query": analysis.original_query,
        "resolved_query": analysis.resolved_query,
        "used_conversation_context": analysis.used_conversation_context,
        "detected_intent": analysis.intent,
        "detected_topic": analysis.topic,
        "detected_pillar": analysis.pillar,
        "entities": analysis.entities,
        "expanded_terms": analysis.expanded_terms,
        "retrieval": retrieval_diag,
        "retry_attempts": retry_count,
        "provider_mode": active_provider,
        "validation": {
            "is_valid": validation.is_valid,
            "grounding_ratio": validation.grounding_ratio,
            "valid_citation_refs": validation.valid_citation_refs,
            "reason": validation.reason,
        },
        "latency_ms": latency_ms,
    }

    return RAGPipelineOutput(
        answer_markdown=answer_md,
        structured_sections=sections,
        detected_pillar=analysis.pillar,
        detected_topic=analysis.topic,
        detected_intent=analysis.intent,
        knowledge_level=knowledge_level,
        abstained=False,
        citations=citations_out,
        suggested_questions=build_suggested_questions(analysis.pillar, passages),
        rag_trace=rag_trace,
    )
