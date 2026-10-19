import re
import unicodedata

# Common bullet point glyphs found in resumes
BULLET_CHARS = r'[\u2022\u2023\u25E6\u2043\u2219\u25AA\u25AB\u25CF\u25CB\u25A0\u25A1\u25B6\u27A4\u2713\u2714\u2013\u2014]'

def clean_resume_text(text: str) -> str:
    """
    Safely clean and normalize raw resume text extracted from PDF or DOCX.
    
    Principles:
    - Deterministic normalization, zero semantic rewriting or summarizing.
    - Preserves dates, phone numbers, emails, URLs, and bullet points.
    - Normalizes line endings, whitespace, and PDF extraction artifacts.
    """
    if not text or not isinstance(text, str):
        return ""

    # 1. Normalize line endings
    cleaned = text.replace('\r\n', '\n').replace('\r', '\n')

    # 2. Remove standard PDF/DOCX page break artifacts and zero-width/control characters
    cleaned = cleaned.replace('\x0c', '\n')  # Form feed (PDF page breaks)
    cleaned = cleaned.replace('\x00', '')    # Null characters
    cleaned = cleaned.replace('\u200b', '')  # Zero-width space
    cleaned = cleaned.replace('\ufeff', '')  # Byte order mark
    cleaned = cleaned.replace('\xad', '')    # Soft hyphen

    # 3. Normalize non-breaking spaces and odd unicode spaces to standard space
    cleaned = cleaned.replace('\xa0', ' ')
    cleaned = cleaned.replace('\u2009', ' ')
    cleaned = cleaned.replace('\u202f', ' ')

    # 4. Standardize common bullet characters into clean standard bullet '• '
    cleaned = re.sub(rf'^[ \t]*{BULLET_CHARS}[ \t]*', '• ', cleaned, flags=re.MULTILINE)

    # 5. Clean each line while preserving indentation and bullet structures
    lines = cleaned.split('\n')
    processed_lines = []
    
    for line in lines:
        # Strip trailing whitespace
        stripped = line.rstrip()
        
        # Collapse multiple spaces within line (except leading whitespace for bullets)
        if stripped:
            # Check if line starts with bullet
            if stripped.startswith('• '):
                bullet_body = re.sub(r'[ \t]{2,}', ' ', stripped[2:].strip())
                processed_lines.append(f"• {bullet_body}")
            else:
                # Collapse repeated tabs/spaces
                line_normalized = re.sub(r'[ \t]{2,}', ' ', stripped.strip())
                processed_lines.append(line_normalized)
        else:
            processed_lines.append("")

    cleaned = '\n'.join(processed_lines)

    # 6. Normalize excessive blank lines (more than 2 consecutive newlines -> 2 newlines)
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)

    return cleaned.strip()
