# VIDYA REST & SSE API Documentation (`/api/v1`)

Interactive OpenAPI / Swagger UI is served automatically at `http://localhost:8000/docs` and ReDoc at `http://localhost:8000/redoc`.

All protected endpoints expect an HTTP header:
```http
Authorization: Bearer <access_token>
```

---

## 1. Authentication & Profile (`/api/v1/auth`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | Public | Register a new learner account and receive JWT token |
| `POST` | `/auth/login` | Public | Authenticate with email & password |
| `GET` | `/auth/me` | Auth | Retrieve current user profile & preferences |
| `PATCH` | `/auth/profile` | Auth | Update full name, knowledge level (`beginner`/`intermediate`/`advanced`), bio, and privacy preferences |
| `POST` | `/auth/change-password` | Auth | Change account password |

---

## 2. Dashboard & Learning Progress (`/api/v1/dashboard`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/dashboard/overview` | Auth | Personalized overview, 3-pillar Tri Hita Karana visual progress, Daily Dharma reflection, recommendations, recent materials & AI chats |
| `GET` | `/dashboard/progress-report` | Auth | Comprehensive learning progress report, assessment score timeline, case history, Dharma reflections, and saved materials |

---

## 3. VIDYA AI Tutor — 12-Stage Advanced RAG (`/api/v1/tutor`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/tutor/ask` | Auth | Synchronous 12-stage Advanced RAG query returning 6-part structured answer, citations, suggested questions, and RAG trace |
| `POST` | `/tutor/stream` | Auth | Server-Sent Events (`text/event-stream`) streaming `meta`, `token`, and `done` payloads |
| `POST` | `/tutor/regenerate` | Auth | Regenerate latest assistant response in a conversation (optionally adapting to a new `knowledge_level`) |
| `GET` | `/tutor/conversations` | Auth | List user's saved conversations |
| `GET` | `/tutor/conversations/{id}` | Auth | Full message history, citations, and RAG traces for a conversation |
| `DELETE` | `/tutor/conversations/{id}` | Auth | Delete a conversation and its messages |
| `GET` | `/tutor/suggested-questions` | Public/Auth | Curated starter questions grouped by Parahyangan, Pawongan, and Palemahan |

---

## 4. Tri Hita Karana Learning (`/api/v1/learning`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/learning/pillars` | Auth | All 3 pillars with completion percentages and topic cards |
| `GET` | `/learning/topics/{slug}` | Auth | Full lesson content, philosophical references, real-life examples, interactive activity, and related AI Tutor questions |
| `POST` | `/learning/topics/{id}/progress` | Auth | Submit interactive reflection activity and mark topic `in_progress` or `completed` |
| `POST` | `/learning/bookmarks` | Auth | Bookmark a learning topic or library document |
| `DELETE` | `/learning/bookmarks/{type}/{id}` | Auth | Remove a saved material |

---

## 5. Case-Based Learning (`/api/v1/cases`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/cases` | Auth | List real-world case scenarios (optional `?pillar=parahyangan\|pawongan\|palemahan`) |
| `GET` | `/cases/{slug}` | Auth | Scenario details, guiding prompts, and user's past submissions |
| `POST` | `/cases/{id}/submit` | Auth | Submit pillar identification, situational analysis, and solution; receives RAG-grounded philosophical feedback & citations |

---

## 6. Knowledge Assessment (`/api/v1/assessments`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/assessments` | Auth | List Parahyangan, Pawongan, Palemahan, and Comprehensive assessments |
| `GET` | `/assessments/{slug}` | Auth | Fetch adaptive difficulty-ordered questions (`easy` → `medium` → `hard`) |
| `POST` | `/assessments/{id}/submit` | Auth | Grade attempt (`pretest` / `practice` / `posttest`), return pillar breakdown and source-backed explanations |
| `GET` | `/assessments/history/me` | Auth | Learner's historical assessment attempts |

---

## 7. Hindu Knowledge Library (`/api/v1/library`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/library/categories` | Auth | Document counts across all 9 Hindu Knowledge Library categories |
| `GET` | `/library/documents` | Auth | Search & filter indexed documents (`search`, `category`, `pillar`, `verification_status`) |
| `GET` | `/library/documents/{slug}` | Auth | Full metadata, provenance, verification status, and page-organized text preview |

---

## 8. Dharma Action (`/api/v1/dharma-action`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/dharma-action/activities` | Auth | Practical activities across Parahyangan, Pawongan, and Palemahan + ethical non-scoring notice |
| `POST` | `/dharma-action/logs` | Auth | Record completed action, personal reflection, and documentation notes |
| `GET` | `/dharma-action/logs/me` | Auth | Learner's personal reflection journal history |

---

## 9. Administrator & RAG Governance (`/api/v1/admin`)

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/admin/overview` | Reviewer/Admin | System health, Qdrant/BM25 vector counts, document governance counts |
| `GET` | `/admin/documents` | Reviewer/Admin | List all documents with indexing progress & verification status |
| `POST` | `/admin/documents/upload` | Reviewer/Admin | Multipart upload (`PDF`, `DOCX`, `TXT`) executing 10-stage ingestion into Qdrant & BM25 |
| `POST` | `/admin/documents/{id}/reindex` | Admin | Re-chunk & re-embed document with active RAG settings |
| `PATCH` | `/admin/documents/{id}/verify` | Reviewer/Admin | Update religious governance verification status & provenance metadata |
| `DELETE` | `/admin/documents/{id}` | Admin | Synchronized deletion across Qdrant, BM25, relational DB, and disk |
| `POST` | `/admin/rag/test-retrieval` | Reviewer/Admin | Diagnostic tester returning Dense, Sparse BM25, RRF, Cross-Encoder Rerank, and Compression output |
| `GET` / `PATCH` | `/admin/rag/config` | Reviewer/Admin | Inspect or update live Advanced RAG hyperparameters |
| `GET` | `/admin/conversations` | Admin | Privacy-controlled anonymized conversation telemetry (excludes opted-out sessions) |
| `POST` | `/admin/content/topics` | Reviewer/Admin | Publish new Tri Hita Karana learning topics |
| `POST` | `/admin/content/questions` | Reviewer/Admin | Add new assessment items |
| `GET` | `/admin/users` / `PATCH /admin/users/{id}` | Admin | Role-based access control & account status management |
| `POST` | `/admin/evaluation/run` | Reviewer/Admin | Execute live RAGAS-aligned benchmark suite across corpus |
| `GET` | `/admin/evaluation/dashboard` | Reviewer/Admin | Retrieve latest + historical RAG metrics and platform educational metrics |
