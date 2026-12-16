"""
Multi-format Document Extractor & Text Cleaner (PDF, DOCX, TXT)
Preserves page boundaries, headings, and philosophical transliterations.
"""

from dataclasses import dataclass
import io
import re
import zipfile
from typing import List, Optional

from defusedxml import ElementTree as SafeET
try:
    import pymupdf as fitz
except ImportError:
    import fitz  # PyMuPDF < 1.24 fallback


@dataclass
class ExtractedPage:
    page_number: int
    text: str
    section_hint: Optional[str] = None


def clean_extracted_text(raw_text: str) -> str:
    """Normalize whitespace and control chars while preserving paragraph breaks and sloka quotes."""
    if not raw_text:
        return ""
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    # Remove zero-width & non-printable control chars except newline and tab
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    # Collapse excessive horizontal spaces
    text = re.sub(r"[ \t]{2,}", " ", text)
    # Fix hyphenated line-wraps common in academic PDFs
    text = re.sub(r"([a-zA-Z])-\n([a-zA-Z])", r"\1\2", text)
    # Collapse >2 consecutive blank lines into double newline
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _detect_heading(page_text: str) -> Optional[str]:
    for line in page_text.split("\n")[:6]:
        stripped = line.strip()
        if 4 <= len(stripped) <= 130:
            if stripped.isupper() or stripped.startswith(("BAB ", "BAGIAN ", "#", "SLOKA ")):
                return stripped.lstrip("# ").strip()
    return None


def extract_from_pdf(file_bytes: bytes) -> List[ExtractedPage]:
    pages: List[ExtractedPage] = []
    with fitz.open(stream=file_bytes, filetype="pdf") as pdf_doc:
        for idx, page in enumerate(pdf_doc, start=1):
            raw = page.get_text("text") or ""
            cleaned = clean_extracted_text(raw)
            if cleaned:
                pages.append(
                    ExtractedPage(
                        page_number=idx,
                        text=cleaned,
                        section_hint=_detect_heading(cleaned),
                    )
                )
    return pages


def extract_from_docx(file_bytes: bytes) -> List[ExtractedPage]:
    """
    Parse OOXML word/document.xml safely using defusedxml, preserving headings,
    paragraphs, tables, and explicit page breaks (<w:br w:type="page"/>).
    """
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    pages: List[ExtractedPage] = []
    current_lines: List[str] = []
    page_num = 1

    with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError("Berkas DOCX tidak valid (word/document.xml tidak ditemukan).")
        xml_bytes = zf.read("word/document.xml")

    root = SafeET.fromstring(xml_bytes)
    body = root.find("w:body", ns)
    if body is None:
        return []

    for elem in body:
        tag_local = elem.tag.split("}")[-1]
        if tag_local == "p":
            # Check for explicit page break inside paragraph
            has_page_break = any(
                br.attrib.get(f"{{{ns['w']}}}type") == "page"
                for br in elem.findall(".//w:br", ns)
            )
            texts = [t.text for t in elem.findall(".//w:t", ns) if t.text]
            para = "".join(texts).strip()
            if para:
                current_lines.append(para)
            if has_page_break and current_lines:
                cleaned = clean_extracted_text("\n\n".join(current_lines))
                if cleaned:
                    pages.append(
                        ExtractedPage(
                            page_number=page_num,
                            text=cleaned,
                            section_hint=_detect_heading(cleaned),
                        )
                    )
                page_num += 1
                current_lines = []
        elif tag_local == "tbl":
            for row in elem.findall(".//w:tr", ns):
                cells = []
                for cell in row.findall(".//w:tc", ns):
                    cell_text = " ".join(
                        t.text.strip() for t in cell.findall(".//w:t", ns) if t.text and t.text.strip()
                    )
                    if cell_text:
                        cells.append(cell_text)
                if cells:
                    current_lines.append(" | ".join(cells))

        # Approximate virtual pagination every ~3200 chars if DOCX has no explicit page breaks
        if sum(len(x) for x in current_lines) >= 3200:
            cleaned = clean_extracted_text("\n\n".join(current_lines))
            if cleaned:
                pages.append(
                    ExtractedPage(
                        page_number=page_num,
                        text=cleaned,
                        section_hint=_detect_heading(cleaned),
                    )
                )
            page_num += 1
            current_lines = []

    if current_lines:
        cleaned = clean_extracted_text("\n\n".join(current_lines))
        if cleaned:
            pages.append(
                ExtractedPage(
                    page_number=page_num,
                    text=cleaned,
                    section_hint=_detect_heading(cleaned),
                )
            )

    return pages


def extract_from_txt(file_bytes: bytes) -> List[ExtractedPage]:
    try:
        decoded = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        decoded = file_bytes.decode("latin-1", errors="replace")

    # Check for explicit [HALAMAN N] or form-feed markers
    marker_pattern = re.compile(r"\[HALAMAN\s+(\d+)\]", re.IGNORECASE)
    matches = list(marker_pattern.finditer(decoded))
    pages: List[ExtractedPage] = []

    if matches:
        for idx, match in enumerate(matches):
            p_num = int(match.group(1))
            start = match.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(decoded)
            segment = clean_extracted_text(decoded[start:end])
            if segment:
                pages.append(
                    ExtractedPage(
                        page_number=p_num,
                        text=segment,
                        section_hint=_detect_heading(segment),
                    )
                )
        return pages

    # Otherwise split by form-feed \f or virtual 3200-char pages
    raw_segments = decoded.split("\f") if "\f" in decoded else [decoded]
    page_counter = 1
    for seg in raw_segments:
        cleaned = clean_extracted_text(seg)
        if not cleaned:
            continue
        if len(cleaned) <= 3500:
            pages.append(
                ExtractedPage(
                    page_number=page_counter,
                    text=cleaned,
                    section_hint=_detect_heading(cleaned),
                )
            )
            page_counter += 1
        else:
            paragraphs = cleaned.split("\n\n")
            buf: List[str] = []
            for p in paragraphs:
                buf.append(p)
                if sum(len(x) for x in buf) >= 3000:
                    page_body = "\n\n".join(buf)
                    pages.append(
                        ExtractedPage(
                            page_number=page_counter,
                            text=page_body,
                            section_hint=_detect_heading(page_body),
                        )
                    )
                    page_counter += 1
                    buf = []
            if buf:
                page_body = "\n\n".join(buf)
                pages.append(
                    ExtractedPage(
                        page_number=page_counter,
                        text=page_body,
                        section_hint=_detect_heading(page_body),
                    )
                )
                page_counter += 1
    return pages


def extract_document_pages(file_bytes: bytes, file_type: str) -> List[ExtractedPage]:
    ft = file_type.lower().lstrip(".")
    if ft == "pdf":
        return extract_from_pdf(file_bytes)
    if ft == "docx":
        return extract_from_docx(file_bytes)
    if ft in ("txt", "md"):
        return extract_from_txt(file_bytes)
    raise ValueError(f"Format berkas '{file_type}' tidak didukung. Gunakan PDF, DOCX, atau TXT.")
