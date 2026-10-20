import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file before reading configuration
load_dotenv(dotenv_path=BASE_DIR / '.env', override=True)

class Config:
    """Base application configuration."""
    BASE_DIR = Path(__file__).resolve().parent
    SECRET_KEY = os.environ.get('SECRET_KEY', 'resume-analyzer-phase1-dev-key-change-in-prod-2026')
    
    # Upload configurations
    UPLOAD_FOLDER = os.path.join(str(BASE_DIR), 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB limit
    
    # Database configurations (SQLite-ready architecture)
    DATABASE_PATH = os.path.join(str(BASE_DIR), 'database', 'resumes.db')
    
    # Application settings
    APP_NAME = "ResumeAI"
    TAGLINE = "Turn Your Resume Into a Stronger Career Profile"
    VERSION = os.environ.get('APP_VERSION', '5.0.0-milestone5')
    BUILD_ID = os.environ.get('APP_BUILD_ID', 'build-2026.10.20-alignment-v2')
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    TESTING = os.environ.get('TESTING', 'False').lower() in ('true', '1', 't')
    TEMPLATES_AUTO_RELOAD = True
    SEND_FILE_MAX_AGE_DEFAULT = 0

    # LLM Settings (Multi-Agent Architecture)
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'huggingface').lower()

    # Hugging Face Inference Providers Configuration
    HF_API_KEY = os.environ.get('HF_API_KEY', '')
    HF_BASE_URL = os.environ.get('HF_BASE_URL', 'https://router.huggingface.co/v1')
    HF_MODEL = os.environ.get('HF_MODEL', 'Qwen/Qwen2.5-Coder-32B-Instruct')

    # Gemini Configuration (preserved as alternative provider)
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', os.environ.get('LLM_API_KEY', ''))
    GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3-flash-preview')
    GEMINI_BASE_URL = os.environ.get('GEMINI_BASE_URL', 'https://generativelanguage.googleapis.com/v1beta')

    # OpenAI Configuration (isolated provider)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')
    OPENAI_BASE_URL = os.environ.get('OPENAI_BASE_URL', '')

    # Provider-aware active model, credentials, and endpoint resolution
    if LLM_PROVIDER in ('huggingface', 'hf', 'hugging_face'):
        _raw_llm_key = os.environ.get('LLM_API_KEY', '')
        LLM_API_KEY = HF_API_KEY or (_raw_llm_key if not _raw_llm_key.startswith('AQ.') else '')
        LLM_MODEL = os.environ.get('LLM_MODEL') or HF_MODEL
        LLM_BASE_URL = os.environ.get('LLM_BASE_URL') or HF_BASE_URL
    elif LLM_PROVIDER == 'gemini':
        LLM_API_KEY = GEMINI_API_KEY or os.environ.get('LLM_API_KEY', '')
        LLM_MODEL = os.environ.get('LLM_MODEL') or GEMINI_MODEL
        LLM_BASE_URL = os.environ.get('LLM_BASE_URL') or GEMINI_BASE_URL
    elif LLM_PROVIDER == 'openai':
        LLM_API_KEY = OPENAI_API_KEY or os.environ.get('LLM_API_KEY', '')
        LLM_MODEL = os.environ.get('LLM_MODEL') or OPENAI_MODEL
        LLM_BASE_URL = os.environ.get('LLM_BASE_URL') or OPENAI_BASE_URL
    else:
        LLM_API_KEY = os.environ.get('LLM_API_KEY', '')
        LLM_MODEL = os.environ.get('LLM_MODEL', 'gpt-4o-mini')
        LLM_BASE_URL = os.environ.get('LLM_BASE_URL', '')

    LLM_TIMEOUT = int(os.environ.get('LLM_TIMEOUT', '60'))
    LLM_MAX_RETRIES = int(os.environ.get('LLM_MAX_RETRIES', '2'))
    LLM_AGENT_STAGGER_SECONDS = float(os.environ.get('LLM_AGENT_STAGGER_SECONDS', '2.0'))
