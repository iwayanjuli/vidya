"""
Module 6 — Hindu Knowledge Library Endpoints:
- 9 authoritative document categories
- Keyword & semantic search, category/pillar/verification filtering
- Full document preview organized by page references, provenance metadata, and verification status
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Document, DocumentChunk, SavedMaterial, User
from app.db.session import get_db

router = APIRouter(prefix="/library", tags=["Hindu Knowledge Library"])

LIBRARY_CATEGORIES = [
    "Hindu scriptures",
    "Bhagavad Gita",
    "Upanishads",
    "Hindu philosophy",
    "Tri Hita Karana literature",
    "Balinese cultural knowledge",
    "Traditional wisdom and Lontar",
    "Religious and customary guidelines",
    "Academic journals and research",
]


@router.get("/categories")
def get_library_categories(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    docs = db.query(Document).filter(Document.indexing_status == "indexed").all()
    counts: Dict[str, int] = {cat: 0 for cat in LIBRARY_CATEGORIES}
    for d in docs:
        counts[d.category] = counts.get(d.category, 0) + 1
    return [{"category": cat, "count": counts.get(cat, 0)} for cat in LIBRARY_CATEGORIES]


@router.get("/documents")
def list_library_documents(
    search: Optional[str] = None,
    category: Optional[str] = None,
    pillar: Optional[str] = None,
    verification_status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    q = db.query(Document).filter(Document.indexing_status == "indexed")

    if category and category != "all":
        q = q.filter(Document.category == category)
    if pillar and pillar not in ("all", ""):
        q = q.filter(Document.primary_pillar == pillar)
    if verification_status and verification_status != "all":
        q = q.filter(Document.verification_status == verification_status)

    if search and search.strip():
        term = f"%{search.strip()}%"
        matching_doc_ids = [
            row[0]
            for row in db.query(DocumentChunk.document_id)
            .filter(DocumentChunk.content.ilike(term))
            .distinct()
            .all()
        ]
        q = q.filter(
            or_(
                Document.title.ilike(term),
                Document.summary.ilike(term),
                Document.author.ilike(term),
                Document.id.in_(matching_doc_ids),
            )
        )

    docs = q.order_by(Document.publication_year.desc().nullslast(), Document.title.asc()).all()
    saved_doc_ids = {
        s.item_id
        for s in db.query(SavedMaterial)
        .filter(SavedMaterial.user_id == current_user.id, SavedMaterial.item_type == "document")
        .all()
    }

    return [
        {
            "id": d.id,
            "slug": d.slug,
            "title": d.title,
            "category": d.category,
            "primary_pillar": d.primary_pillar,
            "source_type": d.source_type,
            "is_local_customary": d.is_local_customary,
            "author": d.author,
            "publisher": d.publisher,
            "publication_year": d.publication_year,
            "language": d.language,
            "summary": d.summary,
            "provenance_notes": d.provenance_notes,
            "verification_status": d.verification_status,
            "verified_by": d.verified_by,
            "page_count": d.page_count,
            "chunk_count": d.chunk_count,
            "file_type": d.file_type,
            "is_saved": d.id in saved_doc_ids,
            "created_at": d.created_at,
        }
        for d in docs
    ]


@router.get("/documents/{slug}")
def get_library_document_preview(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    doc = db.query(Document).filter(Document.slug == slug).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dokumen pustaka tidak ditemukan.",
        )

    chunks = (
        db.query(DocumentChunk)
        .filter(DocumentChunk.document_id == doc.id)
        .order_by(DocumentChunk.page_number.asc(), DocumentChunk.chunk_index.asc())
        .all()
    )

    pages_dict: Dict[int, List[Dict[str, Any]]] = {}
    for ch in chunks:
        pages_dict.setdefault(ch.page_number, []).append(
            {
                "chunk_id": ch.id,
                "chunk_index": ch.chunk_index,
                "section_title": ch.section_title,
                "pillar": ch.pillar,
                "content": ch.content,
            }
        )

    pages_out = [
        {"page_number": p_num, "passages": pages_dict[p_num]}
        for p_num in sorted(pages_dict.keys())
    ]

    is_saved = (
        db.query(SavedMaterial)
        .filter(
            SavedMaterial.user_id == current_user.id,
            SavedMaterial.item_type == "document",
            SavedMaterial.item_id == doc.id,
        )
        .first()
        is not None
    )

    return {
        "id": doc.id,
        "slug": doc.slug,
        "title": doc.title,
        "filename": doc.filename,
        "file_type": doc.file_type,
        "category": doc.category,
        "primary_pillar": doc.primary_pillar,
        "source_type": doc.source_type,
        "is_local_customary": doc.is_local_customary,
        "author": doc.author,
        "publisher": doc.publisher,
        "publication_year": doc.publication_year,
        "language": doc.language,
        "summary": doc.summary,
        "provenance_notes": doc.provenance_notes,
        "verification_status": doc.verification_status,
        "verified_by": doc.verified_by,
        "page_count": doc.page_count,
        "chunk_count": doc.chunk_count,
        "is_saved": is_saved,
        "pages": pages_out,
        "created_at": doc.created_at,
    }
