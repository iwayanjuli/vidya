"""
Stages 1–3 of VIDYA Advanced RAG:
1. Query Understanding (Intent Detection, Entity Recognition, Conversational Coreference Resolution)
2. Query Classification (Topic & Tri Hita Karana Pillar Classification)
3. Query Expansion & Reformulation (Hindu Philosophical Synonyms & Related THK Terminology)
"""

from dataclasses import dataclass, field
import re
from typing import Dict, List, Optional, Tuple

from app.services.ingestion.chunker import classify_pillar


HINDU_SYNONYM_EXPANSIONS: Dict[str, List[str]] = {
    "tri hita karana": ["parahyangan pawongan palemahan", "tiga penyebab keharmonisan kebahagiaan"],
    "parahyangan": ["hubungan manusia dengan tuhan", "ida sang hyang widhi wasa", "brahman sraddha bhakti"],
    "pawongan": ["hubungan antarmanusia", "tat twam asi", "susila ahimsa menyama braya"],
    "palemahan": ["hubungan manusia dengan alam lingkungan", "ekologi hindu bhuana agung konservasi"],
    "tat twam asi": ["chandogya upanishad VI.8.7", "engkau adalah itu", "kesetaraan empati atman"],
    "ahimsa": ["anti kekerasan", "tidak menyakiti", "sarasamuccaya", "perdamaian"],
    "tri kaya parisudha": ["manacika wacika kayika parisudha", "pikiran perkataan perbuatan suci", "sarasamuccaya"],
    "yadnya": ["pengorbanan suci tulus ikhlas", "cakra yadnya bhagavad gita", "satvika yadnya"],
    "subak": ["sistem irigasi tradisional bali", "unesco tri hita karana pertanian air"],
    "tumpek wariga": ["tumpek uduh", "konservasi tumbuh-tumbuhan flora", "sang hyang sangkara"],
    "sad kertih": ["atma kertih jana kertih danu kertih segara kertih wana kertih jagat kertih", "lontar purana bali"],
    "nyepi": ["catur brata penyepian", "amati geni amati karya amati lelungan amati lelanguan"],
    "sampah": ["pengelolaan limbah plastik organik kompos", "green yadnya danu kertih palemahan"],
    "lingkungan": ["ekologi konservasi alam bhumi sukta atharvaveda", "palemahan wana kertih"],
    "toleransi": ["kerukunan multikultural vasudhaiva kutumbakam menyama braya", "pawongan"],
    "perundungan": ["bullying kekerasan verbal wacika parisudha ahimsa", "bhagavad gita V.18"],
    "bullying": ["perundungan wacika parisudha ahimsa", "empati tat twam asi"],
    "tattwa": ["filsafat hindu panca sraddha", "kebenaran hakiki susila acara"],
    "panca sraddha": ["brahman atman karmaphala punarbhawa moksa", "lima keyakinan hindu"],
    "purusartha": ["catur purusartha dharma artha kama moksa", "tujuan hidup hindu"],
    "bumi": ["ibu pertiwi mata bhumih putro aham prthivyah", "atharvaveda bhumi sukta"],
    "pura": ["tempat suci ibadah kesucian etika sembahyang", "parahyangan satvika yadnya"],
}

INTENT_PATTERNS: List[Tuple[str, List[str]]] = [
    ("case_study_analysis", ["kasus", "konflik", "solusi", "masalah", "dilema", "bagaimana sikap", "studi kasus"]),
    ("environmental_values", ["alam", "lingkungan", "sampah", "plastik", "sungai", "hutan", "subak", "tumpek wariga", "ekologi", "iklim", "pohon", "bumi"]),
    ("social_ethics", ["toleransi", "diskriminasi", "intoleransi", "gotong royong", "perundungan", "bullying", "hoaks", "media sosial", "etika", "susila", "ahimsa", "tat twam asi", "tri kaya parisudha"]),
    ("religious_practices", ["upacara", "yadnya", "sembahyang", "pura", "nyepi", "hari suci", "catur brata", "doa", "tri sandhya", "acara"]),
    ("hindu_philosophy", ["filsafat", "tattwa", "upanishad", "bhagavad gita", "veda", "atman", "brahman", "moksa", "karmaphala", "panca sraddha", "purusartha", "sloka", "mantra"]),
    ("tri_hita_karana_applications", ["tri hita karana", "penerapan", "implementasi", "contoh nyata", "kehidupan sehari-hari", "parahyangan", "pawongan", "palemahan"]),
    ("religious_concepts", ["apa itu", "pengertian", "jelaskan", "makna", "arti", "definisi", "sebutkan"]),
]

TOPIC_MAP: List[Tuple[str, List[str]]] = [
    ("Tattwa, Panca Sraddha & Bhakti", ["tattwa", "panca sraddha", "bhakti", "brahman", "atman", "karmaphala", "moksa"]),
    ("Yadnya, Hari Suci & Kesucian Tempat Ibadah", ["yadnya", "cakra yadnya", "satvika", "nyepi", "catur brata", "pura", "tempat suci"]),
    ("Catur Purusartha & Tanggung Jawab Spiritual", ["purusartha", "artha", "kama", "isha upanishad", "isavasyam", "tanggung jawab spiritual"]),
    ("Tat Twam Asi & Ahimsa", ["tat twam asi", "chandogya", "ahimsa", "sama-darsinah", "kesetaraan", "diskriminasi"]),
    ("Susila & Tri Kaya Parisudha", ["susila", "tri kaya parisudha", "manacika", "wacika", "kayika", "sarasamuccaya", "hoaks", "perundungan"]),
    ("Gotong Royong, Menyama Braya & Multikulturalisme", ["gotong royong", "menyama braya", "toleransi", "multikultural", "vasudhaiva", "musyawarah"]),
    ("Ekologi Hindu, Bhumi Sukta & Sistem Subak", ["subak", "bhumi sukta", "mata bhumih", "atharvaveda", "irigasi", "pertanian"]),
    ("Tumpek Wariga, Sad Kertih & Biodiversitas", ["tumpek wariga", "tumpek uduh", "sad kertih", "wana kertih", "danu kertih", "segara kertih", "lontar", "hutan"]),
    ("Pengelolaan Sampah, Green Yadnya & Hidup Berkelanjutan", ["sampah", "plastik", "kompos", "green yadnya", "pencemaran", "berkelanjutan"]),
    ("Falsafah Umum Tri Hita Karana", ["tri hita karana", "parahyangan", "pawongan", "palemahan"]),
]

KNOWN_ENTITIES: List[str] = [
    "Tri Hita Karana", "Parahyangan", "Pawongan", "Palemahan", "Bhagavad Gita",
    "Chandogya Upanishad", "Isha Upanishad", "Atharvaveda", "Yajurveda",
    "Sarasamuccaya", "Bhumi Sukta", "Tat Twam Asi", "Ahimsa", "Tri Kaya Parisudha",
    "Manacika", "Wacika", "Kayika", "Panca Sraddha", "Catur Purusartha",
    "Cakra Yadnya", "Satvika Yadnya", "Green Yadnya", "Subak", "Tumpek Wariga",
    "Nyepi", "Catur Brata Penyepian", "Sad Kertih", "Wana Kertih", "Danu Kertih",
    "Segara Kertih", "Menyama Braya", "Vasudhaiva Kutumbakam", "Lontar Purana Bali",
]

FOLLOWUP_PRONOUNS = (
    "itu", "tersebut", "nya", "tadi", "di atas", "bagian kedua", "bagian ketiga",
    "contohnya", "penerapannya", "slokanya", "sumbernya", "kaitannya",
)


@dataclass
class QueryAnalysisResult:
    original_query: str
    resolved_query: str
    intent: str
    topic: str
    pillar: str
    pillar_scores: Dict[str, int]
    entities: List[str]
    expanded_terms: List[str]
    dense_search_query: str
    sparse_search_query: str
    used_conversation_context: bool = False


def resolve_conversational_context(
    query: str,
    recent_history: Optional[List[Dict[str, str]]] = None,
) -> Tuple[str, bool]:
    """
    Resolve anaphora/follow-up queries using recent user/assistant turns
    without injecting unverified claims.
    """
    if not recent_history:
        return query.strip(), False

    q_lower = query.lower().strip()
    word_count = len(q_lower.split())
    needs_context = word_count <= 7 or any(p in q_lower for p in FOLLOWUP_PRONOUNS)
    if not needs_context:
        return query.strip(), False

    # Find most recent user topic/entities from last 2 user messages
    prior_user_msgs = [m["content"] for m in recent_history if m.get("role") == "user"][-2:]
    if not prior_user_msgs:
        return query.strip(), False

    last_topic_context = prior_user_msgs[-1].strip()
    # Extract entities mentioned in prior user turn or assistant turn
    prior_combined = " ".join(m.get("content", "")[:350] for m in recent_history[-2:])
    carry_entities = [ent for ent in KNOWN_ENTITIES if ent.lower() in prior_combined.lower()]

    if carry_entities:
        anchor = ", ".join(carry_entities[:3])
        resolved = f"{query.strip()} (dalam konteks pembahasan mengenai {anchor})"
        return resolved, True

    if last_topic_context and last_topic_context.lower() != q_lower:
        resolved = f"{query.strip()} (terkait topik sebelumnya: {last_topic_context[:140]})"
        return resolved, True

    return query.strip(), False


def analyze_and_expand_query(
    query: str,
    recent_history: Optional[List[Dict[str, str]]] = None,
    enable_expansion: bool = True,
    pillar_override: Optional[str] = None,
) -> QueryAnalysisResult:
    resolved_query, used_ctx = resolve_conversational_context(query, recent_history)
    lower_q = resolved_query.lower()

    # 1. Intent Detection
    detected_intent = "religious_concepts"
    for intent_name, patterns in INTENT_PATTERNS:
        if any(pat in lower_q for pat in patterns):
            detected_intent = intent_name
            break

    # 2. Topic Classification
    detected_topic = "Falsafah & Implementasi Tri Hita Karana"
    best_topic_hits = 0
    for topic_label, kw_list in TOPIC_MAP:
        hits = sum(1 for kw in kw_list if kw in lower_q)
        if hits > best_topic_hits:
            best_topic_hits = hits
            detected_topic = topic_label

    # 3. Tri Hita Karana Pillar Classification
    detected_pillar, pillar_scores = classify_pillar(resolved_query, default_pillar="general")
    if pillar_override and pillar_override in ("parahyangan", "pawongan", "palemahan"):
        detected_pillar = pillar_override

    # 4. Entity Recognition
    entities = [ent for ent in KNOWN_ENTITIES if ent.lower() in lower_q]

    # 5. Query Expansion preserving original meaning
    expanded_terms: List[str] = []
    if enable_expansion:
        for trigger, expansions in HINDU_SYNONYM_EXPANSIONS.items():
            if trigger in lower_q:
                for exp in expansions:
                    if exp not in expanded_terms:
                        expanded_terms.append(exp)
        # Add pillar semantic anchor if specific pillar detected
        if detected_pillar in ("parahyangan", "pawongan", "palemahan") and not expanded_terms:
            expanded_terms.extend(HINDU_SYNONYM_EXPANSIONS.get(detected_pillar, [])[:1])

    expansion_suffix = " ".join(expanded_terms[:4])
    dense_query = (
        f"{resolved_query} — {expansion_suffix}".strip(" —")
        if expansion_suffix
        else resolved_query
    )
    sparse_query = f"{resolved_query} {' '.join(entities)} {expansion_suffix}".strip()

    return QueryAnalysisResult(
        original_query=query.strip(),
        resolved_query=resolved_query,
        intent=detected_intent,
        topic=detected_topic,
        pillar=detected_pillar,
        pillar_scores=pillar_scores,
        entities=entities,
        expanded_terms=expanded_terms[:5],
        dense_search_query=dense_query,
        sparse_search_query=sparse_query,
        used_conversation_context=used_ctx,
    )
