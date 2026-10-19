from typing import Dict, Any, List
from services.document_processor import process_document
from utils.text_cleaner import clean_resume_text
from services.resume_structure import extract_sections, CANONICAL_SECTIONS


def parse_resume_text(raw_text: str, file_type: str = "text") -> Dict[str, Any]:
    """
    Parse pre-extracted or raw text through cleaning and section detection.
    Guarantees consistent structured output object.
    """
    if not raw_text or not raw_text.strip():
        return {
            "success": False,
            "file_type": file_type,
            "raw_text": raw_text or "",
            "clean_text": "",
            "sections": {sec: "" for sec in CANONICAL_SECTIONS},
            "metadata": {
                "word_count": 0,
                "char_count": 0,
                "sections_detected": [],
                "is_scanned_or_empty": True
            },
            "error": "Resume text is empty or contains no usable content."
        }

    clean_text = clean_resume_text(raw_text)
    sections = extract_sections(clean_text)
    
    # Calculate non-empty detected sections
    detected_section_keys = [sec for sec, val in sections.items() if val.strip()]

    word_count = len(clean_text.split())
    char_count = len(clean_text)

    return {
        "success": True,
        "file_type": file_type,
        "raw_text": raw_text,
        "clean_text": clean_text,
        "sections": sections,
        "metadata": {
            "word_count": word_count,
            "char_count": char_count,
            "sections_detected": detected_section_keys,
            "is_scanned_or_empty": False
        },
        "error": None
    }


def parse_resume_file(file_path: str) -> Dict[str, Any]:
    """
    Complete Phase 2 Document Intelligence pipeline:
    1. Extract raw text from PDF or DOCX file using document_processor.
    2. Clean and normalize text using text_cleaner.
    3. Detect resume sections using resume_structure.
    4. Package into standardized Structured Resume Object for Phase 3.
    """
    doc_result = process_document(file_path)
    file_type = doc_result.get("file_type", "unknown")
    
    if not doc_result.get("success"):
        return {
            "success": False,
            "file_type": file_type,
            "raw_text": "",
            "clean_text": "",
            "sections": {sec: "" for sec in CANONICAL_SECTIONS},
            "metadata": {
                "page_count": doc_result.get("page_count", 0),
                "word_count": 0,
                "char_count": 0,
                "sections_detected": [],
                "is_scanned_or_empty": doc_result.get("is_scanned_or_empty", True)
            },
            "error": doc_result.get("error", "Failed to extract text from document.")
        }

    raw_text = doc_result.get("raw_text", "")
    page_count = doc_result.get("page_count", 1)
    is_scanned = doc_result.get("is_scanned_or_empty", False)

    if not raw_text.strip():
        return {
            "success": False,
            "file_type": file_type,
            "raw_text": "",
            "clean_text": "",
            "sections": {sec: "" for sec in CANONICAL_SECTIONS},
            "metadata": {
                "page_count": page_count,
                "word_count": 0,
                "char_count": 0,
                "sections_detected": [],
                "is_scanned_or_empty": True
            },
            "error": "Document contains no extractable text. Scanned or image-only PDFs require an OCR engine (planned for future phases)."
        }

    parsed = parse_resume_text(raw_text, file_type=file_type)
    parsed["metadata"]["page_count"] = page_count
    parsed["metadata"]["is_scanned_or_empty"] = is_scanned

    return parsed
