"""
retriever.py

Wraps FAISS's similarity search into a small, well-documented function
that returns the top-k most relevant chunks for a question, plus their
source metadata, ready for display or for passing to the GPT generation
step.
"""
from typing import List, Dict, Any

from langchain_community.vectorstores import FAISS


def retrieve_relevant_chunks(vectorstore: FAISS, question: str, k: int = 3) -> List[Dict[str, Any]]:
    """
    Embed `question` and return the k chunks whose embeddings are closest
    to it, along with a relevance score and source metadata.

    Why top-k (k=3) rather than "the single best match" or "everything
    above some threshold":
      - A single chunk is often too narrow: the real answer may span a
        policy's intro sentence and its numbered list, which can land in
        two adjacent chunks.
      - Returning everything above a similarity threshold is unpredictable
        in size and can flood the GPT prompt with marginally relevant text,
        which both costs more tokens and can dilute the answer.
      - A small fixed k (3-5) is a practical middle ground: enough context
        to usually cover the full answer, small enough to keep the prompt
        focused and cheap.

    FAISS's similarity_search_with_score returns (Document, score) pairs
    where a LOWER score means the chunk is MORE similar to the query (it's
    an L2/Euclidean distance, not a 0-1 similarity percentage).
    """
    results = vectorstore.similarity_search_with_score(question, k=k)

    retrieved = []
    for rank, (doc, score) in enumerate(results, start=1):
        retrieved.append(
            {
                "rank": rank,
                "distance_score": round(float(score), 4),
                "source_file": doc.metadata.get("source_file", "unknown"),
                "page_number": doc.metadata.get("page_number"),
                "chunk_id": doc.metadata.get("chunk_id"),
                "text": doc.page_content,
            }
        )
    return retrieved


def format_retrieved_chunks(retrieved: List[Dict[str, Any]]) -> str:
    """Human-readable display of retrieved chunks, used by the CLI and notebook."""
    lines = ["Top matching chunks:"]
    for item in retrieved:
        page_info = f", page {item['page_number']}" if item.get("page_number") else ""
        lines.append(
            f"\n[{item['rank']}] {item['source_file']}{page_info} "
            f"(distance: {item['distance_score']})"
        )
        preview = item["text"][:300].replace("\n", " ")
        lines.append(f"    {preview}{'...' if len(item['text']) > 300 else ''}")
    return "\n".join(lines)


def build_context_string(retrieved: List[Dict[str, Any]]) -> str:
    """
    Concatenate retrieved chunks into a single context block for the GPT
    prompt, with an inline citation tag before each chunk so the model can
    (and is instructed to) mention where each piece of information came
    from.
    """
    parts = []
    for item in retrieved:
        page_info = f", page {item['page_number']}" if item.get("page_number") else ""
        tag = f"[Source: {item['source_file']}{page_info}]"
        parts.append(f"{tag}\n{item['text']}")
    return "\n\n---\n\n".join(parts)
