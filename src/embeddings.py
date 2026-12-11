"""
embeddings.py

Wraps Azure OpenAI's embedding model behind a single factory function, so
the rest of the pipeline never has to know which embedding provider is
in use.

An embedding converts a piece of text into a fixed-length vector of
floating-point numbers such that texts with similar MEANING end up close
together in that vector space, even if they don't share many of the same
words. For example, "password security policy" and "rules for protecting
user passwords" use almost entirely different words but describe closely
related ideas, so a good embedding model places their vectors near each
other. That property -- semantic similarity as geometric distance -- is
what makes vector search possible.
"""
from langchain_openai import AzureOpenAIEmbeddings

from .config import Settings


def get_embeddings(settings: Settings) -> AzureOpenAIEmbeddings:
    """
    Build the Azure OpenAI embeddings client used to embed both the
    document chunks (at index-build time) and the user's query (at
    retrieval time). Using the SAME embedding model/deployment for both
    is required -- vectors produced by two different embedding models are
    not comparable to each other.
    """
    return AzureOpenAIEmbeddings(
        azure_deployment=settings.embedding_deployment,
        azure_endpoint=settings.azure_endpoint,
        api_key=settings.azure_api_key,
        api_version=settings.azure_api_version,
    )
