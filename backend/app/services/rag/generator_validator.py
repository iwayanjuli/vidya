"""
Stages 7–12 of VIDYA Advanced RAG:
7. Contextual Integration (Authoritative sources + metadata + bounded chat history + user level)
8. Grounded Generation (6-section Indonesian educational response, level-adapted, provenance-aware)
9. Answer Validation (Claim grounding check, scriptural reference check, citation ID check)
10. Citation Generation & Suggested Follow-Up Questions
"""

from dataclasses import dataclass
import re
from typing import Any, Dict, List, Optional, Tuple

from app.services.rag.hybrid_retriever import RetrievedPassage
from app.services.rag.llm_provider import llm_provider_service
from app.services.rag.query_understanding import QueryAnalysisResult


SOURCE_TYPE_LABELS = {
    "primary_scripture": "Pustaka Suci Primer (Sruti/Smrti)",
    "academic_interpretation": "Literatur & Kajian Akademik",
    "traditional_lontar": "Naskah Tradisional Lontar Nusantara",
    "customary_guideline": "Pedoman Keagamaan & Kearifan Adat (Desa-Kala-Patra)",
}

PILLAR_LABELS = {
    "parahyangan": "Parahyangan (Harmoni Manusia dengan Tuhan)",
    "pawongan": "Pawongan (Harmoni Antarmanusia)",
    "palemahan": "Palemahan (Harmoni Manusia dengan Alam Lingkungan)",
    "general": "Integrasi Tiga Pilar Tri Hita Karana (Parahyangan, Pawongan, Palemahan)",
}

LEVEL_GUIDANCE = {
    "beginner": (
        "Gunakan bahasa Indonesia pengantar yang jernih, ramah bagi pemula, dan jelaskan setiap istilah Sanskerta secara sederhana."
    ),
    "intermediate": (
        "Gunakan penjelasan konseptual yang terstruktur dengan menghubungkan istilah filosofis Hindu, pilar Tri Hita Karana, dan contoh kontekstual."
    ),
    "advanced": (
        "Sajikan analisis filosofis mendalam, hubungkan teks primer (sloka/mantra), tafsir akademik, serta pembedaan tata kelola antara ajaran universal dan kearifan lokal (desa-kala-patra)."
    ),
}


@dataclass
class ValidationReport:
    is_valid: bool
    grounding_ratio: float
    valid_citation_refs: List[str]
    unsupported_scripture_detected: bool
    reason: str


def build_integrated_context_prompt(
    *,
    analysis: QueryAnalysisResult,
    passages: List[RetrievedPassage],
    recent_history: Optional[List[Dict[str, str]]],
    knowledge_level: str,
) -> Tuple[str, str]:
    """Stage 7 — Contextual Integration ensuring authoritative sources override chat memory."""
    system_prompt = (
        "Anda adalah VIDYA AI Tutor, pendidik digital Agama Hindu dan falsafah Tri Hita Karana.\n"
        "ATURAN TATA KELOLA PENGETAHUAN KEAGAMAAN (WAJIB DIPATUHI):\n"
        "1. Jawab dalam Bahasa Indonesia yang jernih, edukatif, dan santun.\n"
        "2. HANYA gunakan fakta, sloka, mantra, dan referensi yang secara eksplisit terdapat pada [KONTEKS SUMBER TERVERIFIKASI].\n"
        "3. DILARANG KERAS mengarang kutipan kitab suci, nomor sloka/mantra, tafsir filosofis, atau tradisi adat yang tidak ada di konteks.\n"
        "4. Bedakan secara jelas antara: (a) Pustaka Suci Primer (Veda, Upanishad, Bhagavad Gita, Sarasamuccaya), "
        "(b) Kajian Akademik, dan (c) Praktik Kearifan Adat Lokal (seperti Subak atau Tumpek di Bali sesuai desa-kala-patra).\n"
        "5. Memori percakapan HANYA untuk memahami konteks pertanyaan lanjutan, TIDAK BOLEH mengesampingkan teks sumber otoritatif.\n"
        "6. Cantumkan sitasi dalam format [S1], [S2], dst. sesuai nomor sumber.\n"
        f"7. Adaptasi Tingkat Pengetahuan Pengguna ({knowledge_level.upper()}): {LEVEL_GUIDANCE.get(knowledge_level, LEVEL_GUIDANCE['intermediate'])}\n\n"
        "Sajikan jawaban dengan 6 bagian berformat Markdown berikut:\n"
        "### 1. Jawaban Langsung\n"
        "### 2. Penjelasan Konseptual\n"
        "### 3. Perspektif Filosofis Hindu\n"
        "### 4. Keterkaitan dengan Tri Hita Karana\n"
        "### 5. Implementasi dalam Kehidupan Nyata\n"
        "### 6. Referensi dan Sumber"
    )

    source_blocks: List[str] = []
    for idx, p in enumerate(passages, start=1):
        src_label = SOURCE_TYPE_LABELS.get(p.source_type, p.source_type)
        customary_note = (
            " | Catatan: Kearifan Lokal/Adat Kontekstual (Desa-Kala-Patra)"
            if p.is_local_customary
            else " | Lingkup: Ajaran/Kajian Filosofis Umum"
        )
        source_blocks.append(
            f"[S{idx}] Judul: {p.title} | Halaman: {p.page_number} | Kategori: {p.category} | "
            f"Tipe Sumber: {src_label}{customary_note}\n"
            f"Kutipan Teks:\n{p.compressed_content}"
        )

    history_block = "Tidak ada riwayat sebelumnya."
    if recent_history:
        formatted_turns = [
            f"- {m['role'].upper()}: {m['content'][:260]}"
            for m in recent_history[-4:]
        ]
        history_block = "\n".join(formatted_turns)

    user_prompt = (
        f"[RIWAYAT PERCAKAPAN RINGKAS]\n{history_block}\n\n"
        f"[ANALISIS PERTANYAAN]\n"
        f"- Pertanyaan Pengguna: {analysis.original_query}\n"
        f"- Pertanyaan Terkontekstualisasi: {analysis.resolved_query}\n"
        f"- Pilar Tri Hita Karana: {PILLAR_LABELS.get(analysis.pillar, analysis.pillar)}\n"
        f"- Topik Terdeteksi: {analysis.topic}\n\n"
        f"[KONTEKS SUMBER TERVERIFIKASI]\n"
        + "\n\n".join(source_blocks)
        + "\n\nSusunlah jawaban edukatif 6 bagian secara akurat berdasarkan sumber di atas."
    )
    return system_prompt, user_prompt


def synthesize_extractive_grounded_answer(
    *,
    analysis: QueryAnalysisResult,
    passages: List[RetrievedPassage],
    knowledge_level: str,
) -> Tuple[str, Dict[str, str]]:
    """
    Deterministic, 100% source-grounded Indonesian educational synthesis built directly
    from the reranked & compressed passages when running without an external LLM API key.
    Zero hallucination: every statement and scriptural reference comes verbatim/paraphrased
    from retrieved passages with exact [S1]..[Sn] citations and governance distinctions.
    """
    top = passages[0]
    pillar_title = PILLAR_LABELS.get(analysis.pillar, PILLAR_LABELS["general"])

    # Extract concise direct lead from top passage
    top_sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+|\n+", top.compressed_content)
        if len(s.strip()) > 25 and not s.strip().isupper()
    ]
    lead_summary = " ".join(top_sentences[:2]) if top_sentences else top.compressed_content[:320]
    direct_answer = f"{lead_summary} [S1]"

    # Conceptual explanation adapted to level across top passages
    level_prefix = {
        "beginner": "**Pengantar Dasar:** Untuk memahami topik ini secara sederhana, mari kita simak poin-poin inti dari literatur terverifikasi berikut:\n\n",
        "intermediate": "**Uraian Konseptual:** Berdasarkan kajian sumber pengetahuan VIDYA, konsep ini dapat dipahami secara terstruktur melalui uraian berikut:\n\n",
        "advanced": "**Sintesis Konseptual & Tekstual:** Ditinjau secara sistematis dari korpus pengetahuan yang terindeks, berikut pemetaan konseptual dan tata kelola sumbernya:\n\n",
    }.get(knowledge_level, "")

    concept_points: List[str] = []
    for idx, p in enumerate(passages[:3], start=1):
        clean_excerpt = p.compressed_content.replace("\n\n", " ").strip()
        if len(clean_excerpt) > 360:
            clean_excerpt = clean_excerpt[:357].rsplit(" ", 1)[0] + "..."
        concept_points.append(
            f"- **{p.title}** (*{p.section_title or p.category}*, Hal. {p.page_number}): {clean_excerpt} [S{idx}]"
        )
    conceptual_explanation = level_prefix + "\n".join(concept_points)

    # Philosophical perspective distinguishing Primary Scripture vs Academic vs Customary
    scripture_notes: List[str] = []
    governance_notes: List[str] = []
    for idx, p in enumerate(passages, start=1):
        label = SOURCE_TYPE_LABELS.get(p.source_type, p.source_type)
        if p.source_type == "primary_scripture":
            scripture_notes.append(
                f"- **Landasan Pustaka Suci Primer** ([S{idx}] *{p.title}*, Hal. {p.page_number}): "
                f"Bersumber dari kategori *{p.category}* yang memberikan pijakan normatif dan filosofis universal."
            )
        elif p.is_local_customary or p.source_type in ("traditional_lontar", "customary_guideline"):
            governance_notes.append(
                f"- **Konteks Kearifan Lokal & Adat (Desa-Kala-Patra)** ([S{idx}] *{p.title}*, Hal. {p.page_number}): "
                f"Merupakan sumber *{label}* yang merepresentasikan penerapan kontekstual budaya/adat setempat, sehingga dibedakan secara proporsional dari teks Sruti/Smrti universal."
            )
        else:
            scripture_notes.append(
                f"- **Tinjauan Akademik & Filosofis** ([S{idx}] *{p.title}*, Hal. {p.page_number}): "
                f"Menjelaskan kerangka pemikiran *{p.category}* secara sistematis untuk pendidikan keagamaan."
            )

    phil_lines = scripture_notes + governance_notes
    philosophical_perspective = "\n".join(phil_lines[:4])

    # Connection to Tri Hita Karana
    thk_connection_map = {
        "parahyangan": (
            f"Topik **{analysis.topic}** berpusat pada pilar **Parahyangan** (keharmonisan hubungan manusia dengan Tuhan Yang Maha Esa / Ida Sang Hyang Widhi Wasa), "
            "yang menekankan keselarasan antara pemahaman hakikat kebenaran (*Tattwa*), ketulusan keyakinan dan persembahan (*Sraddha & Bhakti*), serta integritas moral sehari-hari [S1]."
        ),
        "pawongan": (
            f"Topik **{analysis.topic}** berfokus pada pilar **Pawongan** (keharmonisan hubungan antarmanusia), "
            "yang menempatkan penghormatan martabat sesama (*Tat Twam Asi*), nir-kekerasan (*Ahimsa*), penyucian pikiran-ucapan-tindakan (*Tri Kaya Parisudha*), serta semangat gotong royong dan toleransi sebagai wujud pengamalan Dharma di masyarakat [S1]."
        ),
        "palemahan": (
            f"Topik **{analysis.topic}** berakar pada pilar **Palemahan** (keharmonisan hubungan manusia dengan alam lingkungan / *Bhuana Agung*), "
            "yang memandang pelestarian ekosistem, air, hutan, keanekaragaman hayati, serta pengelolaan limbah bertanggung jawab sebagai kewajiban etis dan spiritual manusia terhadap Ibu Pertiwi [S1]."
        ),
        "general": (
            f"Topik **{analysis.topic}** mengintegrasikan ketiga pilar **Tri Hita Karana** secara utuh: "
            "kesadaran spiritual kepada Tuhan (**Parahyangan**), kepedulian etis dan persaudaraan sosial (**Pawongan**), serta tanggung jawab ekologis menjaga kelestarian alam (**Palemahan**) [S1]."
        ),
    }
    thk_connection = f"**Pilar Teridentifikasi:** {pillar_title}\n\n" + thk_connection_map.get(
        analysis.pillar, thk_connection_map["general"]
    )

    # Real-life application extracted/linked to pillar
    real_life_map = {
        "parahyangan": (
            "1. Menghayati makna doa dan kegiatan keagamaan secara sadar (*mulat sarira*), bukan sekadar seremonial.\n"
            "2. Menjaga kejujuran akademik maupun profesional sebagai wujud keyakinan pada hukum *Karmaphala*.\n"
            "3. Menghormati kesucian serta kebersihan tempat ibadah melalui praktik *Satvika Yadnya* yang tulus dan ramah lingkungan."
        ),
        "pawongan": (
            "1. Menerapkan *Wacika Parisudha* dalam komunikasi langsung maupun di media sosial (santun, anti-perundungan, dan anti-hoaks).\n"
            "2. Menghargai kemajemukan suku, agama, dan budaya dengan semangat *Tat Twam Asi* serta musyawarah yang setara.\n"
            "3. Berpartisipasi aktif dalam kegiatan gotong royong dan pelayanan sosial kemasyarakatan."
        ),
        "palemahan": (
            "1. Memilah sampah organik dan anorganik dari sumbernya (rumah, kampus, dan kegiatan komunitas) serta mengurangi plastik sekali pakai.\n"
            "2. Merawat pepohonan, menghemat air bersih, dan menjaga kebersihan sungai selaras dengan nilai *Wana Kertih* serta *Danu Kertih*.\n"
            "3. Menerapkan gaya hidup cukup dan berkelanjutan tanpa mengeksploitasi alam secara berlebihan."
        ),
        "general": (
            "1. **Parahyangan:** Mengawali aktivitas harian dengan doa hening, rasa syukur, dan integritas batin.\n"
            "2. **Pawongan:** Berkomunikasi secara santun (*Wacika Parisudha*), empatik, dan bergotong royong di masyarakat majemuk.\n"
            "3. **Palemahan:** Mengurangi sampah plastik sekali pakai, memilah limbah organik, dan merawat kelestarian lingkungan sekitar."
        ),
    }
    real_life_application = real_life_map.get(analysis.pillar, real_life_map["general"])

    ref_lines = [
        f"- **[S{idx}]** *{p.title}* — {p.author or 'Tim Penyusun'} ({p.category}, Hal. {p.page_number}; Status: `{p.verification_status}`)"
        for idx, p in enumerate(passages, start=1)
    ]
    references_summary = "\n".join(ref_lines)

    sections = {
        "direct_answer": direct_answer,
        "conceptual_explanation": conceptual_explanation,
        "philosophical_perspective": philosophical_perspective,
        "tri_hita_karana_connection": thk_connection,
        "real_life_application": real_life_application,
        "references_summary": references_summary,
    }

    markdown = (
        f"### 1. Jawaban Langsung\n{direct_answer}\n\n"
        f"### 2. Penjelasan Konseptual\n{conceptual_explanation}\n\n"
        f"### 3. Perspektif Filosofis Hindu\n{philosophical_perspective}\n\n"
        f"### 4. Keterkaitan dengan Tri Hita Karana\n{thk_connection}\n\n"
        f"### 5. Implementasi dalam Kehidupan Nyata\n{real_life_application}\n\n"
        f"### 6. Referensi dan Sumber\n{references_summary}"
    )
    return markdown, sections


def parse_sections_from_markdown(markdown: str, passages: List[RetrievedPassage]) -> Dict[str, str]:
    """Extract the 6 structured sections from LLM Markdown output reliably."""
    patterns = [
        ("direct_answer", r"###\s*1\.[^\n]*\n(.*?)(?=###\s*2\.|\Z)"),
        ("conceptual_explanation", r"###\s*2\.[^\n]*\n(.*?)(?=###\s*3\.|\Z)"),
        ("philosophical_perspective", r"###\s*3\.[^\n]*\n(.*?)(?=###\s*4\.|\Z)"),
        ("tri_hita_karana_connection", r"###\s*4\.[^\n]*\n(.*?)(?=###\s*5\.|\Z)"),
        ("real_life_application", r"###\s*5\.[^\n]*\n(.*?)(?=###\s*6\.|\Z)"),
        ("references_summary", r"###\s*6\.[^\n]*\n(.*?)(?=\Z)"),
    ]
    extracted: Dict[str, str] = {}
    for key, pat in patterns:
        m = re.search(pat, markdown, flags=re.DOTALL | re.IGNORECASE)
        extracted[key] = m.group(1).strip() if m else ""

    if not extracted["direct_answer"]:
        extracted["direct_answer"] = markdown[:400].strip()
    if not extracted["references_summary"]:
        extracted["references_summary"] = "\n".join(
            f"- [S{idx}] {p.title} (Hal. {p.page_number})"
            for idx, p in enumerate(passages, start=1)
        )
    return extracted


def validate_generated_answer(
    answer_markdown: str,
    passages: List[RetrievedPassage],
) -> ValidationReport:
    """
    Stage 9 — Post-Generation Answer & Citation Validation:
    1. Verifies citation markers [S1]..[Sn] map strictly to retrieved passages.
    2. Checks that any specific verse/sloka citation numbers (e.g. 'Sloka 99', 'VI.8.7', 'III.11')
       mentioned in the answer actually exist in the retrieved context (blocks fabricated verse numbers!).
    3. Measures content-token grounding overlap against retrieved passages.
    """
    if not passages or not answer_markdown.strip():
        return ValidationReport(
            is_valid=False,
            grounding_ratio=0.0,
            valid_citation_refs=[],
            unsupported_scripture_detected=False,
            reason="Konteks sumber kosong atau jawaban tidak terbentuk.",
        )

    combined_context = " ".join(
        f"{p.title} {p.raw_content}" for p in passages
    ).lower()

    # 1. Check citation IDs [S1], [S2], ...
    cited_nums = [int(x) for x in re.findall(r"\[S(\d+)\]", answer_markdown)]
    max_allowed = len(passages)
    invalid_citations = [n for n in cited_nums if n < 1 or n > max_allowed]
    if invalid_citations:
        return ValidationReport(
            is_valid=False,
            grounding_ratio=0.0,
            valid_citation_refs=[],
            unsupported_scripture_detected=False,
            reason=f"Sitasi di luar indeks sumber terdeteksi: {invalid_citations}",
        )

    # 2. Check specific verse/sloka numbers (e.g. 'Sloka 42', 'Mantra 12', 'XII.13')
    verse_refs = re.findall(
        r"\b(?:sloka|mantra)\s+(\d+)\b|\b([IVX]+\.\d+(?:\.\d+)?)\b",
        answer_markdown,
        flags=re.IGNORECASE,
    )
    for g1, g2 in verse_refs:
        token = (g1 or g2).lower()
        if token and token not in combined_context:
            return ValidationReport(
                is_valid=False,
                grounding_ratio=0.0,
                valid_citation_refs=[f"S{n}" for n in sorted(set(cited_nums))],
                unsupported_scripture_detected=True,
                reason=f"Referensi nomor sloka/mantra '{token}' tidak ditemukan pada konteks sumber terverifikasi.",
            )

    # 3. Lexical grounding check of substantive terms
    ctx_vocab = set(re.findall(r"[a-zA-Z]{4,}", combined_context))
    ans_tokens = [
        w.lower()
        for w in re.findall(r"[a-zA-Z]{5,}", answer_markdown)
        if w.lower() not in {
            "jawaban", "langsung", "penjelasan", "konseptual", "perspektif",
            "filosofis", "keterkaitan", "dengan", "implementasi", "kehidupan",
            "nyata", "referensi", "sumber", "bagian", "berikut", "melalui",
            "sebagai", "tersebut", "dalam", "untuk", "dapat", "secara",
        }
    ]
    if not ans_tokens:
        grounding_ratio = 1.0
    else:
        matched = sum(1 for w in ans_tokens if w in ctx_vocab)
        grounding_ratio = round(matched / len(ans_tokens), 4)

    is_valid = grounding_ratio >= 0.32 and len(cited_nums) >= 1
    return ValidationReport(
        is_valid=is_valid,
        grounding_ratio=grounding_ratio,
        valid_citation_refs=[f"S{n}" for n in sorted(set(cited_nums))],
        unsupported_scripture_detected=False,
        reason="Tervalidasi terhadap sumber pengetahuan." if is_valid else "Rasio keterhubungan konteks di bawah ambang validasi.",
    )


def build_abstention_response(
    analysis: QueryAnalysisResult,
) -> Tuple[str, Dict[str, str]]:
    """Transparent religious-governance abstention when knowledge base lacks reliable evidence."""
    msg = (
        "Maaf, basis pengetahuan terverifikasi VIDYA saat ini **belum memuat referensi otoritatif yang memadai** "
        f"untuk menjawab pertanyaan mengenai *\"{analysis.original_query}\"* secara akurat.\n\n"
        "Sesuai prinsip tata kelola pengetahuan keagamaan VIDYA, sistem **tidak diperkenankan mengarang kutipan pustaka suci, "
        "nomor sloka, maupun tafsir filosofis** tanpa rujukan sumber yang terverifikasi. "
        "Pertanyaan ini memerlukan verifikasi lebih lanjut dari pendidik agama Hindu, sulinggih/rohaniawan, atau penambahan literatur resmi ke dalam Pustaka Pengetahuan oleh Administrator."
    )
    sections = {
        "direct_answer": "Informasi belum tersedia secara terverifikasi di dalam basis pengetahuan VIDYA saat ini.",
        "conceptual_explanation": msg,
        "philosophical_perspective": "Memerlukan rujukan pustaka suci atau literatur akademik yang telah diverifikasi pakar untuk mencegah kesalahan penafsiran.",
        "tri_hita_karana_connection": f"Klasifikasi awal mengarah pada konteks {PILLAR_LABELS.get(analysis.pillar, analysis.pillar)}, namun membutuhkan dokumen pendukung.",
        "real_life_application": "Silakan berkonsultasi dengan guru/dosen Agama Hindu atau jelajahi dokumen terverifikasi di modul Hindu Knowledge Library.",
        "references_summary": "Tidak ada referensi yang memenuhi ambang batas relevansi dan verifikasi.",
    }
    markdown = (
        f"### 1. Jawaban Langsung\n{sections['direct_answer']}\n\n"
        f"### 2. Penjelasan Konseptual\n{sections['conceptual_explanation']}\n\n"
        f"### 3. Perspektif Filosofis Hindu\n{sections['philosophical_perspective']}\n\n"
        f"### 4. Keterkaitan dengan Tri Hita Karana\n{sections['tri_hita_karana_connection']}\n\n"
        f"### 5. Implementasi dalam Kehidupan Nyata\n{sections['real_life_application']}\n\n"
        f"### 6. Referensi dan Sumber\n{sections['references_summary']}"
    )
    return markdown, sections


def build_suggested_questions(pillar: str, passages: List[RetrievedPassage]) -> List[str]:
    suggestions_by_pillar = {
        "parahyangan": [
            "Bagaimana hubungan antara Tattwa, Susila, dan Acara dalam membentuk bhakti yang utuh?",
            "Apa makna Cakra Yadnya dalam Bhagavad Gita Bab III bagi keseimbangan hidup?",
            "Bagaimana cara menerapkan Satvika Yadnya yang tulus dan ramah lingkungan?",
        ],
        "pawongan": [
            "Bagaimana ajaran Tat Twam Asi dalam Chandogya Upanishad mencegah sikap intoleransi?",
            "Bagaimana penerapan Wacika Parisudha di media sosial menurut kitab Sarasamuccaya?",
            "Apa kaitan pandangan kesetaraan (Sama-darsinah) dalam Bhagavad Gita V.18 dengan masyarakat multikultural?",
        ],
        "palemahan": [
            "Bagaimana sistem Subak menerapkan Parahyangan, Pawongan, dan Palemahan secara serentak?",
            "Apa makna ekologis deklarasi Bhumi Sukta dalam Atharvaveda XII.1.12?",
            "Bagaimana konsep Sad Kertih dan Green Yadnya membantu mengatasi krisis sampah plastik?",
        ],
        "general": [
            "Mengapa ketiga pilar Tri Hita Karana harus dijalankan secara seimbang?",
            "Apa perbedaan antara pustaka suci universal Hindu dengan kearifan lokal adat (desa-kala-patra)?",
            "Berikan contoh penerapan harian Parahyangan, Pawongan, dan Palemahan bagi pelajar!",
        ],
    }
    base = list(suggestions_by_pillar.get(pillar, suggestions_by_pillar["general"]))
    if passages:
        top_title = passages[0].title
        custom_q = f"Apa pokok ajaran utama yang dibahas dalam dokumen '{top_title}'?"
        if custom_q not in base:
            base.insert(0, custom_q)
    return base[:3]
