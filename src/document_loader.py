"""
document_loader.py

Loads every PDF in data/pdfs/ using LangChain's PyPDFLoader and returns a
flat list of Document objects, one per page, with source metadata attached.
"""
import os
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader


def load_pdfs(pdf_dir: str) -> List[Document]:
    """
    Load every .pdf file found directly inside pdf_dir.

    PyPDFLoader turns each PAGE of a PDF into its own LangChain Document.
    Each Document has:
      - page_content: the extracted text of that page
      - metadata: a dict that PyPDFLoader pre-populates with at least
            {"source": "<path to the pdf>", "page": <0-indexed page number>}

    We additionally inject a clean "source_file" (just the filename, not the
    full path) so downstream code and the final answer's citations don't leak
    the local filesystem path.

    Returns a single flat list combining every page of every PDF, in
    filename-sorted order so results are reproducible between runs.
    """
    if not os.path.isdir(pdf_dir):
        raise FileNotFoundError(f"PDF directory not found: {pdf_dir}")

    pdf_filenames = sorted(f for f in os.listdir(pdf_dir) if f.lower().endswith(".pdf"))
    if not pdf_filenames:
        raise FileNotFoundError(
            f"No PDF files found in {pdf_dir}. Add 2-3 PDFs there before running the pipeline."
        )

    all_documents: List[Document] = []

    for filename in pdf_filenames:
        full_path = os.path.join(pdf_dir, filename)
        loader = PyPDFLoader(full_path)
        # .load() reads the whole file immediately and returns one Document
        # per page. For very large PDF sets, .lazy_load() could be used
        # instead to stream pages, but eager loading keeps this project
        # simple and is fine at this document scale.
        pages = loader.load()

        for page_doc in pages:
            page_doc.metadata["source_file"] = filename
            # PyPDFLoader's "page" metadata is 0-indexed; keep a human-friendly
            # 1-indexed copy too, since that's what people expect in citations.
            if "page" in page_doc.metadata:
                page_doc.metadata["page_number"] = page_doc.metadata["page"] + 1

        all_documents.extend(pages)
        print(f"  Loaded {filename}: {len(pages)} page(s)")

    return all_documents


def summarize_loaded_documents(documents: List[Document]) -> dict:
    """
    Return simple counts describing what was loaded: number of distinct
    source PDFs and total pages across all of them. Used for the chunking
    analysis output and the project report.
    """
    sources = {doc.metadata.get("source_file", "unknown") for doc in documents}
    return {
        "num_source_pdfs": len(sources),
        "num_pages": len(documents),
        "source_files": sorted(sources),
    }
