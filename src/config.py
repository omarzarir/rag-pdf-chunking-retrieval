"""
config.py

Centralized configuration for the RAG pipeline. All secrets are read from
environment variables (via a local .env file, never hardcoded) so the
project can be shared/committed without leaking credentials.

Azure OpenAI is used for both the embedding model and the chat/completion
model, per the course project brief. See .env.example for the variables
this module expects.
"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load variables from a local .env file if present. In production/CI this
# is a no-op and real environment variables set by the host are used instead.
load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__ + "/.."))
PDF_DIR = os.path.join(PROJECT_ROOT, "data", "pdfs")
VECTORSTORE_DIR = os.path.join(PROJECT_ROOT, "vectorstore")
OUTPUTS_DIR = os.path.join(PROJECT_ROOT, "outputs")


@dataclass(frozen=True)
class Settings:
    # --- Azure OpenAI connection ---
    azure_api_key: str
    azure_endpoint: str
    azure_api_version: str
    chat_deployment: str
    embedding_deployment: str

    # --- Chunking parameters ---
    chunk_size: int = 1000
    chunk_overlap: int = 150

    # --- Retrieval parameters ---
    top_k: int = 3


def load_settings() -> Settings:
    """
    Read configuration from environment variables and return a Settings
    object. Raises a clear error naming the missing variable(s) instead of
    failing deep inside an SDK call, so setup mistakes are easy to diagnose.
    """
    required = {
        "AZURE_OPENAI_API_KEY": os.getenv("AZURE_OPENAI_API_KEY", ""),
        "AZURE_OPENAI_ENDPOINT": os.getenv("AZURE_OPENAI_ENDPOINT", ""),
        "AZURE_OPENAI_API_VERSION": os.getenv("AZURE_OPENAI_API_VERSION", ""),
        "AZURE_OPENAI_CHAT_DEPLOYMENT": os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", ""),
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT": os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", ""),
    }

    missing = [k for k, v in required.items() if not v]
    if missing:
        raise EnvironmentError(
            "Missing required environment variable(s): "
            + ", ".join(missing)
            + ".\nCopy .env.example to .env and fill in your Azure OpenAI "
              "credentials before running the pipeline."
        )

    chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "150"))
    top_k = int(os.getenv("TOP_K", "3"))

    return Settings(
        azure_api_key=required["AZURE_OPENAI_API_KEY"],
        azure_endpoint=required["AZURE_OPENAI_ENDPOINT"],
        azure_api_version=required["AZURE_OPENAI_API_VERSION"],
        chat_deployment=required["AZURE_OPENAI_CHAT_DEPLOYMENT"],
        embedding_deployment=required["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        top_k=top_k,
    )
