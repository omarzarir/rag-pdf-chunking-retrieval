"""
vectorstore.py

Builds, saves, and loads the FAISS vector index that stores an embedding
for every document chunk.

What FAISS is:
    FAISS (Facebook AI Similarity Search) is an open-source library for
    storing large numbers of vectors and finding, for a given query
    vector, the vectors closest to it -- far faster than comparing the
    query against every stored vector one by one. Here it holds one vector
    per document chunk.

What the index actually stores:
    For each chunk, FAISS stores the embedding vector plus a link back to
    that chunk's original text and metadata (source_file, page_number,
    chunk_id). A similarity search returns chunks, not just raw vectors.

How similarity search works:
    The query text is embedded with the same embedding model used to build
    the index, and FAISS returns the k stored vectors with the smallest
    distance (LangChain's FAISS wrapper uses Euclidean distance by default,
    which is monotonically related to cosine similarity for normalized
    embedding vectors) to that query vector -- i.e. the chunks whose MEANING
    is closest to the question.

Security note on loading a saved index:
    LangChain's FAISS.load_local() deserializes a pickle file
    (vectorstore/index.pkl) alongside the raw FAISS index. Unpickling data
    from an untrusted source can execute arbitrary code, so recent LangChain
    versions require allow_dangerous_deserialization=True to load one. This
    project only ever loads a vectorstore/ directory that THIS pipeline just
    built locally from its own PDFs -- never a vectorstore downloaded from
    the internet or received from someone else -- so enabling that flag here
    is safe. If you ever add a vectorstore from another source, treat it as
    untrusted and do not load it this way.
"""
import os
from typing import List

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings


def build_vectorstore(chunks: List[Document], embeddings: Embeddings) -> FAISS:
    """
    Embed every chunk and build a new in-memory FAISS index from them.
    This is the step that actually calls the Azure OpenAI embeddings API,
    once per batch of chunks (LangChain batches this internally).
    """
    if not chunks:
        raise ValueError("No chunks provided -- run the loader and splitter first.")
    return FAISS.from_documents(chunks, embeddings)


def save_vectorstore(vectorstore: FAISS, path: str) -> None:
    """
    Persist the FAISS index to disk as two files:
        <path>/index.faiss  -- the raw vector index
        <path>/index.pkl    -- the pickled docstore (chunk text + metadata)
    """
    os.makedirs(path, exist_ok=True)
    vectorstore.save_local(path)
    print(f"Vectorstore saved to: {path}")


def load_vectorstore(path: str, embeddings: Embeddings) -> FAISS:
    """
    Load a previously saved FAISS index from disk. See the module
    docstring for why allow_dangerous_deserialization is safe in this
    project's context (we only ever load an index this same pipeline
    built).
    """
    if not os.path.isdir(path) or not os.listdir(path):
        raise FileNotFoundError(
            f"No saved vectorstore found at {path}. Run the pipeline once to build it first."
        )
    return FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
