"""
chunker.py

Splits loaded page-level Documents into smaller overlapping chunks using
RecursiveCharacterTextSplitter, and computes the chunking metrics the
course brief asks for (total chunks, average/min/max chunk size).
"""
from typing import List, Dict, Any

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(
    documents: List[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> List[Document]:
    """
    Split page-level Documents into smaller chunks.

    chunk_size: target maximum number of characters per chunk. 1000 is a
        reasonable starting point for policy/procedure-style text -- large
        enough to keep a paragraph's context together, small enough that
        embeddings stay focused on one topic and retrieval stays precise.

    chunk_overlap: number of characters repeated between consecutive chunks
        (150 here, ~15% of chunk_size). Overlap prevents a sentence that
        falls right on a chunk boundary from being split in a way that
        destroys its meaning in both halves.

    RecursiveCharacterTextSplitter tries a list of separators in order
    (paragraph breaks, then line breaks, then sentences, then words) and
    only falls back to a harder split when a chunk still doesn't fit --
    which is why it tends to produce more natural chunks than a naive
    fixed-width splitter.

    Each output chunk keeps the metadata of the page Document it came from
    (source_file, page, page_number), so a chunk can always be traced back
    to exactly which PDF and page it came from.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    chunks = splitter.split_documents(documents)

    # Give every chunk a stable, human-readable id, e.g. "employee_policy.pdf#0007"
    for i, chunk in enumerate(chunks):
        source = chunk.metadata.get("source_file", "unknown")
        chunk.metadata["chunk_id"] = f"{source}#{i:04d}"
        chunk.metadata["chunk_char_length"] = len(chunk.page_content)

    return chunks


def compute_chunk_metrics(chunks: List[Document]) -> Dict[str, Any]:
    """
    Compute the chunking analysis metrics required by the course brief:
    total chunk count, average/min/max chunk size (in characters), plus
    a per-source breakdown for the project report.
    """
    if not chunks:
        return {
            "total_chunks": 0,
            "average_chunk_size": 0,
            "min_chunk_size": 0,
            "max_chunk_size": 0,
            "chunks_per_source": {},
        }

    lengths = [len(c.page_content) for c in chunks]

    chunks_per_source: Dict[str, int] = {}
    for c in chunks:
        src = c.metadata.get("source_file", "unknown")
        chunks_per_source[src] = chunks_per_source.get(src, 0) + 1

    return {
        "total_chunks": len(chunks),
        "average_chunk_size": round(sum(lengths) / len(lengths), 1),
        "min_chunk_size": min(lengths),
        "max_chunk_size": max(lengths),
        "chunks_per_source": dict(sorted(chunks_per_source.items())),
    }


def print_chunking_analysis(load_summary: Dict[str, Any], metrics: Dict[str, Any]) -> None:
    """Pretty-print the chunking analysis block used throughout the project (CLI, notebook, report)."""
    print("\n========== CHUNKING ANALYSIS ==========")
    print(f"Documents loaded:    {load_summary['num_source_pdfs']}")
    print(f"Pages processed:     {load_summary['num_pages']}")
    print(f"Total chunks:        {metrics['total_chunks']}")
    print(f"Average chunk size:  {metrics['average_chunk_size']} characters")
    print(f"Minimum chunk size:  {metrics['min_chunk_size']} characters")
    print(f"Maximum chunk size:  {metrics['max_chunk_size']} characters")
    print("Chunks per source:")
    for src, count in metrics["chunks_per_source"].items():
        print(f"  - {src}: {count}")
    print("========================================\n")
