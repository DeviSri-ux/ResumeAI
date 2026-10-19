import os
import uuid
from datetime import datetime, timezone
from werkzeug.utils import secure_filename

from utils.logger import scrub_secrets

def sanitize_and_generate_filename(original_filename):
    """
    Sanitize the uploaded file's original name and prepend a UUID & timestamp
    to prevent collision, overwrite, or directory traversal attacks.
    Returns (safe_storage_filename, unique_id).
    """
    unique_id = str(uuid.uuid4())
    # Strip path separators first to neutralize directory traversal attempts
    raw_base = os.path.basename(original_filename or "resume.pdf").strip()
    safe_base = secure_filename(raw_base)
    
    # If secure_filename stripped everything (e.g. non-ASCII characters only)
    if not safe_base or safe_base.startswith('.'):
        ext = raw_base.rsplit('.', 1)[-1].lower() if '.' in raw_base else 'pdf'
        if ext not in ('pdf', 'docx'):
            ext = 'pdf'
        safe_base = f"resume.{ext}"
    
    timestamp = datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')
    short_uuid = unique_id[:8]
    safe_storage_filename = f"{timestamp}_{short_uuid}_{safe_base}"
    
    return safe_storage_filename, unique_id

def format_file_size(size_in_bytes):
    """Format byte size into human-readable string (KB or MB)."""
    if size_in_bytes is None:
        return "0 KB"
    
    if size_in_bytes < 1024:
        return f"{size_in_bytes} B"
    elif size_in_bytes < 1024 * 1024:
        return f"{size_in_bytes / 1024:.1f} KB"
    else:
        return f"{size_in_bytes / (1024 * 1024):.2f} MB"
