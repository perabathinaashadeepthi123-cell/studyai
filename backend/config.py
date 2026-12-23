"""Application configuration for StudyAI."""
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE pairs from .env without overriding existing env vars."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


_load_dotenv(BASE_DIR / ".env")

DB_PATH = Path(os.environ.get("STUDYAI_DB_PATH", str(DATA_DIR / "studyai.db")))
SECRET_FILE = DATA_DIR / ".secret_key"

def _load_or_create_secret() -> str:
    env_secret = os.environ.get("STUDYAI_SECRET_KEY")
    if env_secret:
        return env_secret
    if SECRET_FILE.exists():
        content = SECRET_FILE.read_text(encoding="utf-8").strip()
        if content:
            return content
    generated = secrets.token_hex(32)
    SECRET_FILE.write_text(generated, encoding="utf-8")
    return generated

SECRET_KEY = _load_or_create_secret()
TOKEN_TTL_SECONDS = int(os.environ.get("STUDYAI_TOKEN_TTL", str(60 * 60 * 24 * 7)))  # 7 days
HOST = os.environ.get("STUDYAI_HOST", "127.0.0.1")
PORT = int(os.environ.get("STUDYAI_PORT", "8080"))

# Optional external AI API keys for live LLM doubt solving
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
