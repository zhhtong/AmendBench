from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

SUPPORTED_SUFFIXES = {".txt", ".md", ".docx", ".pdf"}


class DocumentIngestionError(ValueError):
    pass


@dataclass(frozen=True)
class DocumentFragment:
    text: str
    location: str


@dataclass(frozen=True)
class ExtractedDocument:
    filename: str
    text: str
    fragments: list[DocumentFragment]


def _text_document(filename: str, content: bytes) -> ExtractedDocument:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as error:
        raise DocumentIngestionError("Text documents must be UTF-8 encoded.") from error
    lines = text.splitlines()
    return ExtractedDocument(
        filename=filename,
        text=text,
        fragments=[DocumentFragment(line, f"line:{index}") for index, line in enumerate(lines, start=1) if line.strip()],
    )


def _docx_document(filename: str, content: bytes) -> ExtractedDocument:
    try:
        from docx import Document
    except ImportError as error:
        raise DocumentIngestionError("DOCX support requires the amendbench[documents] extra.") from error
    document = Document(BytesIO(content))
    fragments = [
        DocumentFragment(paragraph.text.strip(), f"paragraph:{index}")
        for index, paragraph in enumerate(document.paragraphs, start=1)
        if paragraph.text.strip()
    ]
    for table_index, table in enumerate(document.tables, start=1):
        for row_index, row in enumerate(table.rows, start=1):
            for cell_index, cell in enumerate(row.cells, start=1):
                text = cell.text.strip()
                if text:
                    fragments.append(DocumentFragment(text, f"table:{table_index}/row:{row_index}/cell:{cell_index}"))
    return ExtractedDocument(filename=filename, text="\n".join(fragment.text for fragment in fragments), fragments=fragments)


def _pdf_document(filename: str, content: bytes) -> ExtractedDocument:
    try:
        from pypdf import PdfReader
    except ImportError as error:
        raise DocumentIngestionError("PDF support requires the amendbench[documents] extra.") from error
    reader = PdfReader(BytesIO(content))
    fragments = [
        DocumentFragment((page.extract_text() or "").strip(), f"page:{index}")
        for index, page in enumerate(reader.pages, start=1)
        if (page.extract_text() or "").strip()
    ]
    if not fragments:
        raise DocumentIngestionError("No extractable PDF text found; scanned PDFs require OCR and human review.")
    return ExtractedDocument(filename=filename, text="\n".join(fragment.text for fragment in fragments), fragments=fragments)


def extract_document(filename: str, content: bytes) -> ExtractedDocument:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise DocumentIngestionError(f"Unsupported document type: {suffix or '[none]'}")
    if not content:
        raise DocumentIngestionError("Document content is empty.")
    if suffix in {".txt", ".md"}:
        return _text_document(filename, content)
    if suffix == ".docx":
        return _docx_document(filename, content)
    return _pdf_document(filename, content)
