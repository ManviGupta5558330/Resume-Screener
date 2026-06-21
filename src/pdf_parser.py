"""
PDF resume parsing module.

Extracts and cleans raw text from PDF resumes using PyMuPDF (fitz).
Designed to be tolerant of messy, real-world resume formatting
(multi-column layouts, headers/footers, odd whitespace).
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

import fitz  # PyMuPDF


@dataclass
class ParsedResume:
    filename: str
    text: str
    word_count: int
    is_likely_scanned: bool
    error: str = ""


def clean_text(raw_text: str) -> str:
    """Collapse whitespace, strip control/non-printable characters, normalize line breaks."""
    text = raw_text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Keep tab, newline, carriage return, printable ASCII, and common unicode ranges.
    text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u00A0-\uFFFF]", "", text)
    return text.strip()


def _build_result(filename: str, raw_text: str) -> ParsedResume:
    cleaned = clean_text(raw_text)
    word_count = len(cleaned.split())
    # Heuristic: scanned/image-only PDFs return almost no extractable text.
    is_likely_scanned = word_count < 20
    return ParsedResume(
        filename=filename,
        text=cleaned,
        word_count=word_count,
        is_likely_scanned=is_likely_scanned,
    )


def extract_text_from_path(file_path: str) -> ParsedResume:
    """Parse a PDF given a path on disk."""
    filename = Path(file_path).name
    try:
        doc = fitz.open(file_path)
        pages_text = [page.get_text("text") for page in doc]
        doc.close()
        return _build_result(filename, "\n".join(pages_text))
    except Exception as e:
        return ParsedResume(filename=filename, text="", word_count=0, is_likely_scanned=False, error=str(e))


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> ParsedResume:
    """Parse a PDF given in-memory bytes (used for Streamlit file uploads)."""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages_text = [page.get_text("text") for page in doc]
        doc.close()
        return _build_result(filename, "\n".join(pages_text))
    except Exception as e:
        return ParsedResume(filename=filename, text="", word_count=0, is_likely_scanned=False, error=str(e))


def parse_resumes(uploaded_files) -> List[ParsedResume]:
    """Parse a batch of Streamlit UploadedFile objects."""
    results = []
    for f in uploaded_files:
        file_bytes = f.read()
        results.append(extract_text_from_bytes(file_bytes, f.name))
    return results
