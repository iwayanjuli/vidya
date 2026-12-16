"""
Comprehensive End-to-End Integration, Security & RAG Evaluation Tests for VIDYA.
Tests real FastAPI endpoints, JWT RBAC security, 10-stage Document Ingestion (Qdrant BGE-M3 + BM25),
12-stage Advanced RAG pipeline, Post-generation Claim & Sloka Validation, Abstention Governance,
and all 8 Educational & Administrative Modules.
"""

import io
import zipfile
from fastapi.testclient import TestClient
import pytest

from app.main import app
from app.services.rag.generator_validator import validate_generated_answer
from app.services.rag.hybrid_retriever import RetrievedPassage


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _auth_header(client: TestClient, email: str, password: str) -> dict:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_and_authentication_rbac(client: TestClient):
    # 1. Health endpoint
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"

    # 2. Unauthorized access rejected
    unauth = client.get("/api/v1/dashboard/overview")
    assert unauth.status_code == 401

    # 3. Invalid password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "siswa@vidya.edu", "password": "WrongPassword123!"},
    )
    assert bad_login.status_code == 401

    # 4. Learner RBAC blocked from Admin endpoints (403 Forbidden)
    learner_headers = _auth_header(client, "siswa@vidya.edu", "VidyaSiswa2026!")
    forbidden = client.get("/api/v1/admin/users", headers=learner_headers)
    assert forbidden.status_code == 403

    # 5. Admin allowed on Admin endpoints
    admin_headers = _auth_header(client, "admin@vidya.edu", "VidyaAdmin2026!")
    allowed = client.get("/api/v1/admin/overview", headers=admin_headers)
    assert allowed.status_code == 200
    data = allowed.json()
    assert data["counts"]["documents_indexed"] >= 9
    assert data["index_telemetry"]["dense_vectors_count"] >= 40


def test_advanced_rag_tutor_grounding_memory_and_abstention(client: TestClient):
    headers = _auth_header(client, "siswa@vidya.edu", "VidyaSiswa2026!")

    # 1. Grounded Tri Hita Karana / Subak question
    ask_resp = client.post(
        "/api/v1/tutor/ask",
        headers=headers,
        json={
            "query": "Bagaimana sistem Subak di Bali mengimplementasikan ketiga pilar Tri Hita Karana?",
            "knowledge_level": "intermediate",
        },
    )
    assert ask_resp.status_code == 200, ask_resp.text
    ans = ask_resp.json()
    assert ans["abstained"] is False
    assert ans["detected_pillar"] == "palemahan"
    assert len(ans["citations"]) >= 1
    assert any("Subak" in c["title"] for c in ans["citations"])
    assert "direct_answer" in ans["structured_sections"]
    assert "tri_hita_karana_connection" in ans["structured_sections"]
    conv_id = ans["conversation_id"]

    # 2. Follow-up question using conversational memory coreference resolution
    followup = client.post(
        "/api/v1/tutor/ask",
        headers=headers,
        json={
            "query": "Apa kaitannya dengan ajaran Sad Kertih?",
            "conversation_id": conv_id,
            "knowledge_level": "advanced",
        },
    )
    assert followup.status_code == 200
    f_json = followup.json()
    assert f_json["conversation_id"] == conv_id
    assert f_json["rag_trace"]["used_conversation_context"] is True

    # 3. Out-of-domain question triggers transparent religious-governance abstention
    abstain_resp = client.post(
        "/api/v1/tutor/ask",
        headers=headers,
        json={
            "query": "Bagaimana konfigurasi kernel kompilasi driver GPU Vulkan di FreeBSD 14?",
            "knowledge_level": "beginner",
        },
    )
    assert abstain_resp.status_code == 200
    assert abstain_resp.json()["abstained"] is True


def test_post_generation_sloka_fabrication_guard():
    """Ensure validator catches fabricated sloka/verse numbers not present in retrieved passages."""
    sample_passage = RetrievedPassage(
        chunk_id="c1",
        document_id="d1",
        document_slug="upanishad-tat-twam-asi",
        title="Upanishad: Tat Twam Asi",
        author="Maharsi",
        category="Upanishads",
        pillar="pawongan",
        source_type="primary_scripture",
        is_local_customary=False,
        verification_status="verified",
        page_number=1,
        section_title="Chandogya",
        raw_content="Chandogya Upanishad VI.8.7 mengajarkan Mahavakya Tat Tvam Asi tentang kesatuan Atman.",
        compressed_content="Chandogya Upanishad VI.8.7 mengajarkan Mahavakya Tat Tvam Asi tentang kesatuan Atman.",
        rerank_score=0.92,
    )

    # Fabricated Sloka 999 must be rejected!
    hallucinated_md = (
        "### 1. Jawaban Langsung\n"
        "Ajaran Tat Tvam Asi dijelaskan dalam Chandogya Upanishad Sloka 999 tentang kesatuan Atman [S1]."
    )
    rep_bad = validate_generated_answer(hallucinated_md, [sample_passage])
    assert rep_bad.is_valid is False
    assert rep_bad.unsupported_scripture_detected is True

    # Accurate VI.8.7 reference must pass!
    grounded_md = (
        "### 1. Jawaban Langsung\n"
        "Chandogya Upanishad VI.8.7 mengajarkan Mahavakya Tat Tvam Asi tentang kesatuan Atman [S1]."
    )
    rep_good = validate_generated_answer(grounded_md, [sample_passage])
    assert rep_good.is_valid is True


def _build_minimal_docx(paragraph_text: str) -> bytes:
    buf = io.BytesIO()
    xml_content = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
    <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
      <w:body>
        <w:p><w:r><w:t>{paragraph_text}</w:t></w:r></w:p>
      </w:body>
    </w:document>"""
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("word/document.xml", xml_content)
    return buf.getvalue()


def test_admin_docx_ingestion_retrieval_and_synchronized_deletion(client: TestClient):
    admin_headers = _auth_header(client, "admin@vidya.edu", "VidyaAdmin2026!")
    docx_bytes = _build_minimal_docx(
        "Kajian Ekologi Palemahan Mandala Hijau menegaskan bahwa konservasi mata air pegunungan "
        "dan pengomposan daun upacara merupakan praktik Danu Kertih dan Wana Kertih yang berkelanjutan."
    )

    upload_resp = client.post(
        "/api/v1/admin/documents/upload",
        headers=admin_headers,
        files={
            "file": (
                "ekologi_mandala_hijau.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={
            "title": "Kajian Ekologi Mandala Hijau Nusantara",
            "category": "Academic journals and research",
            "primary_pillar": "palemahan",
            "source_type": "academic_interpretation",
            "verification_status": "expert_reviewed",
        },
    )
    assert upload_resp.status_code == 201, upload_resp.text
    new_doc_id = upload_resp.json()["document"]["id"]

    # Duplicate upload detection (SHA-256) must reject with 400
    dup_resp = client.post(
        "/api/v1/admin/documents/upload",
        headers=admin_headers,
        files={"file": ("dup.docx", docx_bytes, "application/octet-stream")},
        data={"title": "Duplikat Dokumen"},
    )
    assert dup_resp.status_code == 400

    # Test Hybrid Retrieval finds the newly ingested DOCX
    ret_resp = client.post(
        "/api/v1/admin/rag/test-retrieval",
        headers=admin_headers,
        json={"query": "konservasi mata air pegunungan Mandala Hijau", "top_k": 5},
    )
    assert ret_resp.status_code == 200
    titles = [r["title"] for r in ret_resp.json()["results"]]
    assert "Kajian Ekologi Mandala Hijau Nusantara" in titles

    # Delete document & synchronize Qdrant + BM25
    del_resp = client.delete(f"/api/v1/admin/documents/{new_doc_id}", headers=admin_headers)
    assert del_resp.status_code == 200


def test_educational_modules_and_rag_evaluation(client: TestClient):
    learner_headers = _auth_header(client, "siswa@vidya.edu", "VidyaSiswa2026!")
    admin_headers = _auth_header(client, "admin@vidya.edu", "VidyaAdmin2026!")

    # 1. Learning Pillars & Topic Completion
    pillars = client.get("/api/v1/learning/pillars", headers=learner_headers).json()["pillars"]
    assert len(pillars) == 3
    first_topic = pillars[0]["topics"][0]
    prog_res = client.post(
        f"/api/v1/learning/topics/{first_topic['id']}/progress",
        headers=learner_headers,
        json={
            "status": "completed",
            "activity_response": "Tattwa, Susila, dan Acara saling menyempurnakan ketulusan bhakti.",
            "activity_completed": True,
        },
    )
    assert prog_res.status_code == 200

    # 2. Case-Based Learning Submission
    cases = client.get("/api/v1/cases", headers=learner_headers).json()
    assert len(cases) >= 6
    target_case = cases[0]
    case_sub = client.post(
        f"/api/v1/cases/{target_case['id']}/submit",
        headers=learner_headers,
        json={
            "selected_pillar": target_case["pillar"],
            "user_analysis": "Pelaksanaan upacara di Pura wajib dilandasi Tattwa, Susila, dan ketulusan Satvika Yadnya tanpa merendahkan sesama umat.",
            "proposed_solution": "Mengedukasi pemuda tentang kesucian tempat suci, etika Satvika Yadnya, dan menyediakan tempat pemilahan sampah Green Yadnya.",
        },
    )
    assert case_sub.status_code == 200
    assert case_sub.json()["pillar_is_correct"] is True

    # 3. Knowledge Assessment Pre-Test Submission
    assessments = client.get("/api/v1/assessments", headers=learner_headers).json()
    comp_ass = next(a for a in assessments if a["pillar"] == "comprehensive")
    session_q = client.get(f"/api/v1/assessments/{comp_ass['slug']}", headers=learner_headers).json()
    answers_payload = [
        {"question_id": q["id"], "selected_option_id": q["options"][0]["id"]}
        for q in session_q["questions"]
    ]
    quiz_sub = client.post(
        f"/api/v1/assessments/{comp_ass['id']}/submit",
        headers=learner_headers,
        json={"assessment_stage": "pretest", "answers": answers_payload},
    )
    assert quiz_sub.status_code == 200
    assert "score_percent" in quiz_sub.json()

    # 4. Hindu Knowledge Library Search & Preview
    docs = client.get("/api/v1/library/documents?search=Subak", headers=learner_headers).json()
    assert len(docs) >= 1
    preview = client.get(f"/api/v1/library/documents/{docs[0]['slug']}", headers=learner_headers)
    assert preview.status_code == 200
    assert len(preview.json()["pages"]) >= 1

    # 5. Dharma Action Reflection Logging
    acts = client.get("/api/v1/dharma-action/activities", headers=learner_headers).json()
    assert "governance_notice" in acts
    first_act = acts["activities"][0]
    log_res = client.post(
        "/api/v1/dharma-action/logs",
        headers=learner_headers,
        json={
            "activity_id": first_act["id"],
            "action_date": "2026-12-15",
            "location_context": "Rumah",
            "personal_reflection": "Menghayati makna mantra penyucian diri menghadirkan ketenangan pikiran sebelum belajar.",
        },
    )
    assert log_res.status_code == 201

    # 6. Admin RAGAS-aligned Benchmark Evaluation Execution
    eval_res = client.post("/api/v1/admin/evaluation/run", headers=admin_headers)
    assert eval_res.status_code == 200, eval_res.text
    metrics = eval_res.json()["metrics"]
    assert metrics["retrieval_recall_at_k"] >= 0.8
    assert metrics["citation_accuracy"] >= 0.95
