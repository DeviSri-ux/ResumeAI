import os
from config import Config
from utils.helpers import sanitize_and_generate_filename

def save_uploaded_file(file_storage):
    """
    Saves an uploaded file to the configured safe upload directory with a sanitized,
    unique filename.
    Returns (unique_id, safe_filename, file_path, file_size).
    """
    upload_dir = os.path.abspath(Config.UPLOAD_FOLDER)
    os.makedirs(upload_dir, exist_ok=True)
    
    original_filename = file_storage.filename or "resume.pdf"
    safe_filename, unique_id = sanitize_and_generate_filename(original_filename)
    
    file_path = os.path.join(upload_dir, safe_filename)
    
    # Ensure file_path is strictly within upload_dir (prevent traversal)
    abs_file_path = os.path.abspath(file_path)
    if os.path.commonpath([upload_dir, abs_file_path]) != upload_dir:
        raise ValueError("Invalid target file path detected.")
    
    file_storage.save(file_path)
    
    file_size = os.path.getsize(file_path)
    return unique_id, safe_filename, file_path, file_size

def get_file_path(filename):
    """Resolve and verify safe file path."""
    if not filename:
        return None
    upload_dir = os.path.abspath(Config.UPLOAD_FOLDER)
    safe_name = os.path.basename(str(filename).strip())
    safe_path = os.path.abspath(os.path.join(upload_dir, safe_name))
    if os.path.commonpath([upload_dir, safe_path]) != upload_dir:
        return None
    if os.path.exists(safe_path):
        return safe_path
    return None
