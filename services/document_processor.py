import os
import logging
from typing import Dict, Any, Optional

try:
    import pymupdf  # Modern PyMuPDF import
except ImportError:
    try:
        import fitz as pymupdf
    except ImportError:
        pymupdf = None

try:
    import docx
except ImportError:
    docx = None

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {"pdf", "docx"}


def detect_file_type(file_path: str) -> str:
    """Extract lowercase file extension without dot using os.path.splitext."""
    if not file_path:
        return "unknown"
    _, ext = os.path.splitext(str(file_path).strip())
    if not ext:
        return "unknown"
    return ext.lstrip(".").lower()


def extract_text_from_pdf(file_path: str) -> Dict[str, Any]:
    """
    Extract text page by page from a PDF document using PyMuPDF.
    Safely opens and closes document, handling multi-page and empty pages.
    """
    if pymupdf is None:
        return {
            "success": False,
            "file_type": "pdf",
            "raw_text": "",
            "error": "PyMuPDF dependency is not installed."
        }

    doc = None
    try:
        doc = pymupdf.open(file_path)
        page_count = len(doc)
        
        if page_count == 0:
            return {
                "success": False,
                "file_type": "pdf",
                "raw_text": "",
                "page_count": 0,
                "is_scanned_or_empty": True,
                "error": "PDF contains zero pages."
            }

        page_texts = []
        for page_idx in range(page_count):
            try:
                page = doc.load_page(page_idx)
                text = page.get_text("text")
                if text:
                    page_texts.append(text)
            except Exception as page_err:
                logger.warning(f"Failed extracting text from page {page_idx}: {page_err}")
                continue

        raw_text = "\n\n".join(page_texts).strip()
        is_scanned_or_empty = len(raw_text) == 0

        return {
            "success": True,
            "file_type": "pdf",
            "raw_text": raw_text,
            "page_count": page_count,
            "is_scanned_or_empty": is_scanned_or_empty,
            "error": "Document contains no selectable text (may be image/scanned)" if is_scanned_or_empty else None
        }

    except Exception as e:
        logger.error(f"Error opening or reading PDF '{os.path.basename(file_path)}': {str(e)}")
        return {
            "success": False,
            "file_type": "pdf",
            "raw_text": "",
            "error": f"Failed to parse PDF document: {str(e)}"
        }
    finally:
        if doc is not None:
            try:
                doc.close()
            except Exception:
                pass


def extract_text_from_docx(file_path: str) -> Dict[str, Any]:
    """
    Extract text from a DOCX document using python-docx.
    Extracts text from paragraphs and tables, preserving reading order.
    """
    if docx is None:
        return {
            "success": False,
            "file_type": "docx",
            "raw_text": "",
            "error": "python-docx dependency is not installed."
        }

    try:
        doc = docx.Document(file_path)
        content_parts = []

        # Extract paragraphs
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                content_parts.append(text)

        # Extract table contents in reading order
        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                # Deduplicate identical adjacent cells (often created by merged cells)
                deduped_cells = []
                for cell_text in row_cells:
                    if not deduped_cells or deduped_cells[-1] != cell_text:
                        deduped_cells.append(cell_text)
                if deduped_cells:
                    content_parts.append(" | ".join(deduped_cells))

        raw_text = "\n".join(content_parts).strip()
        is_empty = len(raw_text) == 0

        return {
            "success": True,
            "file_type": "docx",
            "raw_text": raw_text,
            "page_count": 1,
            "is_scanned_or_empty": is_empty,
            "error": "Document contains no text" if is_empty else None
        }

    except Exception as e:
        logger.error(f"Error opening or reading DOCX '{os.path.basename(file_path)}': {str(e)}")
        return {
            "success": False,
            "file_type": "docx",
            "raw_text": "",
            "error": f"Failed to parse DOCX document: {str(e)}"
        }


def process_document(file_path: str) -> Dict[str, Any]:
    """
    Orchestrate document processing:
    1. Validates existence and file size.
    2. Detects file type.
    3. Dispatches to PDF or DOCX extractor.
    4. Returns uniform status dictionary.
    """
    if not file_path or not os.path.exists(file_path):
        return {
            "success": False,
            "file_type": "unknown",
            "raw_text": "",
            "error": f"File does not exist: {file_path}"
        }

    try:
        if os.path.getsize(file_path) == 0:
            return {
                "success": False,
                "file_type": detect_file_type(file_path),
                "raw_text": "",
                "error": "File is empty (0 bytes)."
            }
    except Exception as stat_err:
        return {
            "success": False,
            "file_type": "unknown",
            "raw_text": "",
            "error": f"Could not inspect file: {str(stat_err)}"
        }

    ext = detect_file_type(file_path)
    if ext not in SUPPORTED_EXTENSIONS:
        return {
            "success": False,
            "file_type": ext,
            "raw_text": "",
            "error": f"Unsupported file type '.{ext}'. Only PDF and DOCX are supported."
        }

    if ext == "pdf":
        return extract_text_from_pdf(file_path)
    elif ext == "docx":
        return extract_text_from_docx(file_path)

    return {
        "success": False,
        "file_type": ext,
        "raw_text": "",
        "error": f"Handler for .{ext} not implemented."
    }
