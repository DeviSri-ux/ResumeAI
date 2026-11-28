import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file without overriding platform-injected variables (e.g. Vercel)
load_dotenv(dotenv_path=BASE_DIR / '.env', override=False)

IS_VERCEL = bool(os.environ.get('VERCEL') or os.environ.get('VERCEL_ENV'))


def _default_db_path() -> str:
    env_path = os.environ.get('DATABASE_PATH', '').strip()
    if env_path:
        return env_path
    if IS_VERCEL:
        return '/tmp/resumeai.db'
    return os.path.join(str(BASE_DIR), 'database', 'resumes.db')


def _default_upload_folder() -> str:
    env_path = os.environ.get('UPLOAD_FOLDER', '').strip()
    if env_path:
        return env_path
    if IS_VERCEL:
        return '/tmp/resumeai_uploads'
    return os.path.join(str(BASE_DIR), 'uploads')


class Config:
    """Base application configuration."""
    BASE_DIR = Path(__file__).resolve().parent
    IS_VERCEL = IS_VERCEL
    SECRET_KEY = (
        os.environ.get('SECRET_KEY')
        or os.environ.get('FLASK_SECRET_KEY')
        or 'resume-analyzer-phase1-dev-key-change-in-prod-2026'
    )

    # Session & Cookie Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.environ.get('SESSION_COOKIE_SAMESITE', 'Lax')
    SESSION_COOKIE_SECURE = IS_VERCEL or os.environ.get('SESSION_COOKIE_SECURE', 'False').lower() in ('true', '1', 't')
    PREFERRED_URL_SCHEME = 'https' if IS_VERCEL else 'http'

    # Upload configurations
    UPLOAD_FOLDER = _default_upload_folder()
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB limit

    # Database configurations (SQLite-ready architecture; uses /tmp on Vercel serverless)
    DATABASE_PATH = _default_db_path()

    # Demo Account Configuration (server-side only; never exposed to browser JS)
    DEMO_USER_EMAIL = os.environ.get('DEMO_USER_EMAIL', 'demo@resumeai.app')
    DEMO_USER_NAME = os.environ.get('DEMO_USER_NAME', 'Alex Morgan')
    DEMO_USER_PASSWORD = os.environ.get('DEMO_USER_PASSWORD', 'ResumeAI-Demo-2026!')

    # Application settings
    APP_NAME = "ResumeAI"
    TAGLINE = "Turn Your Resume Into a Stronger Career Profile"
    VERSION = os.environ.get('APP_VERSION', '5.0.0-milestone5')
    BUILD_ID = os.environ.get('APP_BUILD_ID', 'build-2026.09.26-m5')
    ASSET_VERSION = os.environ.get('ASSET_VERSION', '5.0.0')
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    TESTING = os.environ.get('TESTING', 'False').lower() in ('true', '1', 't')
    TEMPLATES_AUTO_RELOAD = not IS_VERCEL
    SEND_FILE_MAX_AGE_DEFAULT = 3600 if IS_VERCEL else 0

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
