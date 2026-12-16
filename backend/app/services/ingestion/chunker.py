"""
Concept-Preserving Semantic Chunker & Automatic Tri Hita Karana Classifier.
Protects scriptural sloka + translation pairs and philosophical definitions from
being split mid-concept, while enriching metadata with pillar, category, and page references.
"""

from dataclasses import dataclass, field
import re
from typing import Any, Dict, List, Optional, Tuple

from app.services.ingestion.extractor import ExtractedPage


PILLAR_KEYWORDS: Dict[str, List[str]] = {
    "parahyangan": [
        "parahyangan", "brahman", "sang hyang widhi", "tuhan", "tattwa", "sraddha",
        "panca sraddha", "bhakti", "yadnya", "dewa yadnya", "pura", "sembahyang",
        "tri sandhya", "nyepi", "catur brata", "moksa", "dhyana", "karmaphala",
        "punarbhawa", "cakra yadnya", "satvika yadnya", "tempat suci",
    ],
    "pawongan": [
        "pawongan", "tat twam asi", "tat tvam asi", "ahimsa", "susila",
        "tri kaya parisudha", "manacika", "wacika", "kayika", "menyama braya",
        "gotong royong", "toleransi", "vasudhaiva kutumbakam", "multikultural",
        "diskriminasi", "intoleransi", "sama-darsinah", "karuna", "musyawarah",
        "perundungan", "manusia", "sosial", "empati",
    ],
    "palemahan": [
        "palemahan", "alam", "lingkungan", "ekologi", "subak", "tumpek wariga",
        "tumpek uduh", "bhumi sukta", "mata bhumih", "pertiwi", "sampah",
        "plastik", "kompos", "hutan", "wana kertih", "danu kertih", "segara kertih",
        "sad kertih", "konservasi", "biodiversitas", "bhuana agung", "sungai",
        "berkelanjutan", "green yadnya", "irigasi",
    ],
}

CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "Bhagavad Gita": ["bhagavad gita", "karma yoga", "bhakti yoga", "sloka", "arjuna", "krsna"],
    "Upanishads": ["upanishad", "chandogya", "isha upanishad", "isavasyam", "mahavakya", "svetaketu"],
    "Hindu scriptures": ["atharvaveda", "yajurveda", "rgveda", "sarasamuccaya", "bhumi sukta", "sruti"],
    "Traditional wisdom and Lontar": ["lontar", "sad kertih", "purana bali", "wana kertih", "danu kertih"],
    "Balinese cultural knowledge": ["subak", "tumpek wariga", "bali", "awig-awig", "unesco", "nyepi"],
    "Religious and customary guidelines": ["pedoman", "tempat suci", "tata krama", "etika yadnya", "green yadnya"],
    "Academic journals and research": ["penelitian", "jurnal", "empiris", "abstrak", "pedagogi", "evaluasi"],
    "Tri Hita Karana literature": ["tri hita karana", "parahyangan", "pawongan", "palemahan"],
    "Hindu philosophy": ["tattwa", "panca sraddha", "catur purusartha", "filsafat hindu"],
}


def classify_pillar(text: str, default_pillar: str = "general") -> Tuple[str, Dict[str, int]]:
    lower = text.lower()
    scores: Dict[str, int] = {"parahyangan": 0, "pawongan": 0, "palemahan": 0}
    for pillar, kw_list in PILLAR_KEYWORDS.items():
        for kw in kw_list:
            if kw in lower:
                scores[pillar] += 2 if len(kw.split()) > 1 else 1

    max_score = max(scores.values())
    if max_score == 0:
        return default_pillar, scores

    top_pillars = [p for p, s in scores.items() if s == max_score]
    if len(top_pillars) > 1 and scores[top_pillars[0]] >= 3:
        # Multi-pillar synthesis passage
        return default_pillar if default_pillar in top_pillars else "general", scores
    return top_pillars[0], scores


def classify_document_category(text: str, fallback: str = "Tri Hita Karana literature") -> str:
    lower = text.lower()
    best_cat = fallback
    best_score = 0
    for cat, kw_list in CATEGORY_KEYWORDS.items():
        score = sum(2 if kw in lower else 0 for kw in kw_list)
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat


@dataclass
class SemanticChunk:
    chunk_index: int
    page_number: int
    section_title: Optional[str]
    content: str
    token_count: int
    pillar: str
    metadata: Dict[str, Any] = field(default_factory=dict)


def _group_atomic_blocks(paragraphs: List[str]) -> List[str]:
    """
    Merge consecutive paragraphs that form an indivisible philosophical unit:
    e.g., a Sloka/Mantra header + quoted Sanskrit text + 'Terjemahan:' + 'Makna Filosofis:'.
    """
    blocks: List[str] = []
    i = 0
    while i < len(paragraphs):
        curr = paragraphs[i].strip()
        if not curr:
            i += 1
            continue

        merged = [curr]
        # Look ahead if current block introduces a sloka/mantra or quote and next is Terjemahan
        while i + 1 < len(paragraphs):
            nxt = paragraphs[i + 1].strip()
            is_scripture_intro = bool(
                re.search(r"(Sloka\s+\d+|Mantra\s+\d+|:\s*$)", merged[-1], re.IGNORECASE)
            )
            is_translation_or_meaning = nxt.lower().startswith(
                ("terjemahan:", '"', "“", "makna filosofis")
            )
            if (is_scripture_intro or is_translation_or_meaning) and (
                sum(len(x) for x in merged) + len(nxt) <= 1350
            ):
                merged.append(nxt)
                i += 1
            else:
                break
        blocks.append("\n\n".join(merged))
        i += 1
    return blocks


def _split_long_block(block: str, max_chars: int) -> List[str]:
    if len(block) <= max_chars:
        return [block]
    sentences = re.split(r"(?<=[.!?])\s+", block)
    sub_chunks: List[str] = []
    current: List[str] = []
    curr_len = 0
    for sent in sentences:
        if curr_len + len(sent) + 1 > max_chars and current:
            sub_chunks.append(" ".join(current).strip())
            current = [sent]
            curr_len = len(sent)
        else:
            current.append(sent)
            curr_len += len(sent) + 1
    if current:
        sub_chunks.append(" ".join(current).strip())
    return sub_chunks


def semantic_chunk_pages(
    pages: List[ExtractedPage],
    doc_metadata: Dict[str, Any],
    chunk_size: int = 650,
    chunk_overlap: int = 110,
) -> List[SemanticChunk]:
    """
    Chunk extracted pages into concept-preserving semantic chunks.
    chunk_size and chunk_overlap are measured in characters (approx 100-160 tokens at 650 chars),
    preserving sloka/translation integrity and page provenance.
    """
    chunks: List[SemanticChunk] = []
    chunk_idx = 0
    active_section: Optional[str] = None
    default_pillar = doc_metadata.get("primary_pillar", "general")

    for page in pages:
        if page.section_hint:
            active_section = page.section_hint

        raw_paragraphs = [p.strip() for p in page.text.split("\n\n") if p.strip()]
        atomic_blocks = _group_atomic_blocks(raw_paragraphs)

        buffer_blocks: List[str] = []
        buffer_len = 0

        for block in atomic_blocks:
            # Update section heading if block is a clear heading line
            if len(block) <= 120 and (
                block.isupper() or block.startswith(("BAB ", "BAGIAN "))
            ):
                active_section = block

            expanded_units = _split_long_block(block, max(chunk_size + 250, 900))

            for unit in expanded_units:
                if buffer_len + len(unit) + 2 > chunk_size and buffer_blocks:
                    chunk_text = "\n\n".join(buffer_blocks).strip()
                    pillar, pillar_scores = classify_pillar(chunk_text, default_pillar)
                    token_est = max(1, len(chunk_text.split()))
                    chunks.append(
                        SemanticChunk(
                            chunk_index=chunk_idx,
                            page_number=page.page_number,
                            section_title=active_section,
                            content=chunk_text,
                            token_count=token_est,
                            pillar=pillar,
                            metadata={
                                **doc_metadata,
                                "page_number": page.page_number,
                                "section_title": active_section or doc_metadata.get("title", ""),
                                "chunk_pillar": pillar,
                                "pillar_scores": pillar_scores,
                            },
                        )
                    )
                    chunk_idx += 1

                    # Preserve semantic overlap tail from previous chunk
                    if chunk_overlap > 0 and buffer_blocks:
                        tail = buffer_blocks[-1]
                        if len(tail) > chunk_overlap:
                            # Take last sentence(s) up to chunk_overlap
                            sents = re.split(r"(?<=[.!?])\s+", tail)
                            overlap_sents: List[str] = []
                            for s in reversed(sents):
                                if sum(len(x) for x in overlap_sents) + len(s) <= chunk_overlap + 80:
                                    overlap_sents.insert(0, s)
                                else:
                                    break
                            tail = " ".join(overlap_sents).strip()
                        buffer_blocks = [tail] if tail else []
                        buffer_len = len(tail) if tail else 0
                    else:
                        buffer_blocks = []
                        buffer_len = 0

                buffer_blocks.append(unit)
                buffer_len += len(unit) + 2

        if buffer_blocks:
            chunk_text = "\n\n".join(buffer_blocks).strip()
            if chunk_text:
                pillar, pillar_scores = classify_pillar(chunk_text, default_pillar)
                token_est = max(1, len(chunk_text.split()))
                chunks.append(
                    SemanticChunk(
                        chunk_index=chunk_idx,
                        page_number=page.page_number,
                        section_title=active_section,
                        content=chunk_text,
                        token_count=token_est,
                        pillar=pillar,
                        metadata={
                            **doc_metadata,
                            "page_number": page.page_number,
                            "section_title": active_section or doc_metadata.get("title", ""),
                            "chunk_pillar": pillar,
                            "pillar_scores": pillar_scores,
                        },
                    )
                )
                chunk_idx += 1

    return chunks
