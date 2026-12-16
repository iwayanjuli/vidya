# VIDYA Testing, Security & RAG Evaluation Guide

## 1. Automated Backend & RAG Integration Test Suite

Run the complete end-to-end `pytest` suite from the `backend/` directory:

```powershell
cd backend
pytest -v
```

### What the Test Suite Verifies:
1. **Authentication & RBAC Security**:
   - Registration, bcrypt password hashing, JWT issuance, invalid credential rejection (`401`), and role-based authorization (`403` when a `learner` attempts `/admin/*` endpoints).
2. **10-Stage Document Ingestion Pipeline**:
   - Multi-page extraction (`TXT`, `DOCX`, `PDF`), text cleaning, automatic Tri Hita Karana pillar & category classification, concept-preserving semantic chunking, SHA-256 duplicate rejection, Qdrant (`BAAI/bge-m3`) dense indexing, `BM25` (`bm25s` + `PySastrawi`) sparse indexing, and synchronized deletion.
3. **12-Stage Advanced RAG Pipeline & Religious Governance**:
   - Query understanding, conversational follow-up coreference resolution, Hindu philosophical query expansion, Hybrid Retrieval with Reciprocal Rank Fusion (RRF), Cross-Encoder Reranking (`BAAI/bge-reranker-base`), Contextual Compression, 6-section Grounded Indonesian Educational Generation, Post-generation Claim & Sloka Validation (blocking fabricated verse numbers), and transparent Abstention on out-of-domain queries.
4. **Educational Modules Workflow**:
   - Dashboard progress calculation across *Parahyangan*, *Pawongan*, and *Palemahan*.
   - Tri Hita Karana Learning completion & bookmarking.
   - Case-Based Learning RAG-grounded philosophical feedback.
   - Adaptive Knowledge Assessment (`pretest` & `posttest` learning gain tracking).
   - Hindu Knowledge Library search, filtering, and page-referenced preview.
   - Dharma Action reflection logging (with non-scoring governance).
5. **RAG & Educational Evaluation Engine**:
   - Live execution of the benchmark suite measuring `Faithfulness`, `Answer Relevancy`, `Context Precision`, `Context Recall`, `Retrieval Recall@K`, and `Citation Accuracy`.

---

## 2. Evaluation Metrics Specification

### Technical RAG Metrics (RAGAS-Aligned)
- **Faithfulness**: Fraction of substantive claims in the generated explanation that are lexically/semantically supported by the retrieved and reranked passages.
- **Answer Relevancy**: Cosine similarity in `BAAI/bge-m3` embedding space between the user's question and the generated answer summary.
- **Context Precision**: Average Precision@K weighting whether ground-truth authoritative documents are ranked at the top positions after Cross-Encoder reranking.
- **Context Recall**: Coverage ratio of expected philosophical concepts and scriptural anchors within the retrieved context window.
- **Retrieval Recall@K**: Proportion of authoritative target documents retrieved within Top-K results.
- **Citation Accuracy**: Percentage of inline `[S1]..[Sn]` markers resolving to valid retrieved source documents.

### Educational Impact Metrics
- **Pre-Test vs. Post-Test Gain**: Tracks conceptual growth on Comprehensive Tri Hita Karana assessments (`Post-Test Average - Pre-Test Average`).
- **Pillar Mastery**: Disaggregated comprehension accuracy across *Parahyangan*, *Pawongan*, and *Palemahan*.
- **Case Analysis Competency**: Tracks learners' ability to identify the core Tri Hita Karana pillar and formulate ethically grounded solutions to real-world scenarios.
- **Ethical Governance Rule**: Assessment scores and Dharma Action reflection counts strictly represent *educational progress and habit reflection*, never spiritual worth or religious devotion ranking.
