import os
from config import Config

def get_file_extension(filename):
    """Extract lowercase file extension without the dot using os.path.splitext."""
    if not filename:
        return ''
    _, ext = os.path.splitext(str(filename).strip())
    return ext.lstrip('.').lower()

def validate_file_extension(filename):
    """
    Check if the file has an allowed extension (.pdf or .docx).
    Returns (is_valid, error_message).
    """
    if not filename:
        return False, "File must have an extension (.pdf or .docx)."
    
    ext = get_file_extension(filename)
    if not ext:
        return False, "File must have an extension (.pdf or .docx)."
    
    if ext not in Config.ALLOWED_EXTENSIONS:
        allowed_list = ', '.join([f'.{e.upper()}' for e in sorted(Config.ALLOWED_EXTENSIONS)])
        return False, f"Unsupported file format '{ext}'. Only {allowed_list} files are supported."
    
    return True, None

def validate_file_upload(file_storage):
    """
    Validate the uploaded file object for presence, empty content, and size.
    Returns (is_valid, error_message, file_size).
    """
    if not file_storage or not getattr(file_storage, 'filename', None) or not str(file_storage.filename).strip():
        return False, "Please select a resume file to upload.", 0
    
    filename = str(file_storage.filename).strip()
    ext = get_file_extension(filename)
    
    is_ext_valid, ext_error = validate_file_extension(filename)
    if not is_ext_valid:
        return False, ext_error, 0
    
    # Check file size by seeking and verify format signature
    try:
        file_storage.seek(0, os.SEEK_END)
        file_size = file_storage.tell()
        file_storage.seek(0)  # Rewind to beginning
        
        if file_size == 0:
            return False, "The uploaded file is empty (0 bytes). Please upload a valid resume.", 0
            
        if file_size > Config.MAX_CONTENT_LENGTH:
            max_mb = Config.MAX_CONTENT_LENGTH / (1024 * 1024)
            return False, f"File size exceeds the {max_mb:.0f}MB limit.", file_size
            
        # Ensure extension is bound within this scope
        current_ext = ext or get_file_extension(filename)
        
        # Verify magic byte header signature
        header = file_storage.read(8)
        file_storage.seek(0)  # Always rewind
        
        if current_ext == 'pdf':
            if not header.startswith(b'%PDF'):
                return False, "File content is not a valid PDF document (missing PDF header signature).", file_size
        elif current_ext == 'docx':
            if not (header.startswith(b'PK\x03\x04') or header.startswith(b'PK')):
                return False, "File content is not a valid DOCX document (missing DOCX/ZIP header signature).", file_size
                
        return True, None, file_size
    except Exception as e:
        return False, f"Could not read uploaded file: {str(e)}", 0

def validate_target_role(role):
    """
    Validate target job role.
    Returns (is_valid, error_message, cleaned_role).
    """
    if not role or not str(role).strip():
        return False, "Target job role is required. Please specify a role.", ""
    
    # Strip null bytes and non-printable control characters
    import re
    raw_role = re.sub(r'[\x00-\x1f\x7f]', '', str(role)).strip()
    cleaned_role = ' '.join(raw_role.split())
    
    if len(cleaned_role) < 2:
        return False, "Target job role must be at least 2 characters long.", cleaned_role
    
    if len(cleaned_role) > 100:
        return False, "Target job role cannot exceed 100 characters.", cleaned_role
    
    return True, None, cleaned_role

def validate_job_description(jd):
    """
    Validate optional job description.
    Returns (is_valid, error_message, cleaned_jd).
    """
    if not jd:
        return True, None, ""
    
    # Strip null bytes and non-printable control characters (preserve \t, \n, \r)
    import re
    cleaned_jd = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', str(jd)).strip()
    if len(cleaned_jd) > 20000:
        return False, "Job description cannot exceed 20,000 characters.", cleaned_jd
    
    return True, None, cleaned_jd
