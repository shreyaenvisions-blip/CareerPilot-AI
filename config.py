"""Central configuration. Loads the project .env independent of launch directory."""
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b").strip()
try:
    OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
except ValueError:
    OLLAMA_NUM_CTX = 8192


def make_langfuse_handler(session_id: str | None = None):
    """Return a Langfuse LangChain callback if credentials and SDK are available.

    Observability is optional: application analysis must continue when Langfuse is
    unconfigured or unreachable. Never print secret values.
    """
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "").strip()
    base_url = (os.getenv("LANGFUSE_BASE_URL") or os.getenv("LANGFUSE_HOST") or "https://cloud.langfuse.com").strip()
    if not public_key or not secret_key:
        return None, "Langfuse is not configured; analysis will run without tracing."
    os.environ["LANGFUSE_PUBLIC_KEY"] = public_key
    os.environ["LANGFUSE_SECRET_KEY"] = secret_key
    os.environ["LANGFUSE_BASE_URL"] = base_url
    try:
        from langfuse import get_client
        from langfuse.langchain import CallbackHandler
        client = get_client()
        # The callback uses the configured SDK client; auth_check is deliberately
        # not run on every page interaction because it adds a network dependency.
        handler = CallbackHandler()
        return handler, None
    except Exception as exc:
        return None, f"Langfuse callback unavailable ({type(exc).__name__}). Analysis will still run locally."
