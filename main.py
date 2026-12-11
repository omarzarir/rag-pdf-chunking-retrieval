"""
main.py

End-to-end entry point for the RAG PDF Retrieval pipeline.

Run with:
    python main.py

What this script does, in order:
    1. Load every PDF in data/pdfs/ (PyPDFLoader).
    2. Split the loaded pages into overlapping chunks (RecursiveCharacterTextSplitter).
    3. Print the chunking analysis (total chunks, average/min/max chunk size).
    4. Generate embeddings for every chunk and build a FAISS vector index
       (requires valid Azure OpenAI credentials in .env).
    5. Save the FAISS index to vectorstore/.
    6. Run a fixed sample query end-to-end (retrieval + GPT answer) and
       print the result, so a single run demonstrates the whole pipeline.
    7. Drop into an interactive prompt so you can ask further questions,
       until you type "exit".

Steps 1-3 need no API key at all and will always run. Steps 4 onward call
Azure OpenAI and will raise a clear error if .env is not configured -- see
README.md "Environment Configuration".
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import load_settings, PDF_DIR, VECTORSTORE_DIR, OUTPUTS_DIR
from src.document_loader import load_pdfs, summarize_loaded_documents
from src.chunker import split_documents, compute_chunk_metrics, print_chunking_analysis
from src.embeddings import get_embeddings
from src.vectorstore import build_vectorstore, save_vectorstore
from src.retriever import format_retrieved_chunks
from src.rag_pipeline import answer_question

SAMPLE_QUESTION = "What are the password requirements mentioned in the information security policy?"


def write_metrics_file(load_summary, metrics, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("RAG PDF Retrieval Pipeline -- Chunking Metrics\n")
        f.write("=" * 48 + "\n")
        f.write(f"Documents loaded:    {load_summary['num_source_pdfs']}\n")
        f.write(f"Pages processed:     {load_summary['num_pages']}\n")
        f.write(f"Total chunks:        {metrics['total_chunks']}\n")
        f.write(f"Average chunk size:  {metrics['average_chunk_size']} characters\n")
        f.write(f"Minimum chunk size:  {metrics['min_chunk_size']} characters\n")
        f.write(f"Maximum chunk size:  {metrics['max_chunk_size']} characters\n")
        f.write("\nChunks per source:\n")
        for src, count in metrics["chunks_per_source"].items():
            f.write(f"  - {src}: {count}\n")


def append_retrieval_result(path, result):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write("\n" + "=" * 60 + "\n")
        f.write(f"QUESTION: {result['question']}\n\n")
        f.write(format_retrieved_chunks(result["retrieved_chunks"]))
        f.write("\n\nANSWER:\n")
        f.write(str(result["answer"]))
        f.write("\n")


def main():
    print("=" * 50)
    print("RAG PDF RETRIEVAL PIPELINE")
    print("=" * 50)

    # ---- Steps 1-2: Load + chunk (no API key required) ----
    print("\nLoading documents...\n")
    documents = load_pdfs(PDF_DIR)
    load_summary = summarize_loaded_documents(documents)

    print("\nCreating chunks...")
    settings = None
    try:
        settings = load_settings()
        chunk_size, chunk_overlap = settings.chunk_size, settings.chunk_overlap
    except EnvironmentError:
        # Chunking itself doesn't need Azure credentials -- fall back to the
        # documented defaults so steps 1-3 still work with no .env at all.
        chunk_size, chunk_overlap = 1000, 150

    chunks = split_documents(documents, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    metrics = compute_chunk_metrics(chunks)
    print_chunking_analysis(load_summary, metrics)
    write_metrics_file(load_summary, metrics, os.path.join(OUTPUTS_DIR, "metrics.txt"))

    # ---- Steps 4-5: Embeddings + FAISS (requires Azure OpenAI credentials) ----
    if settings is None:
        try:
            settings = load_settings()
        except EnvironmentError as e:
            print("\n[STOPPING HERE]")
            print(str(e))
            print(
                "\nChunking metrics above were computed for real from the PDFs in "
                "data/pdfs/. Configure .env with your Azure OpenAI credentials and "
                "re-run `python main.py` to continue through embeddings, FAISS, "
                "retrieval, and GPT generation."
            )
            return

    print("Creating embeddings and building FAISS vectorstore...")
    try:
        embeddings = get_embeddings(settings)
        vs = build_vectorstore(chunks, embeddings)
        save_vectorstore(vs, VECTORSTORE_DIR)
    except Exception as e:
        print("\n[ERROR] Could not build the vectorstore via Azure OpenAI.")
        print(f"Details: {e}")
        print(
            "\nCheck AZURE_OPENAI_* values in .env (endpoint, API key, API version, "
            "and embedding deployment NAME must match your Azure resource exactly). "
            "See README.md -> Troubleshooting."
        )
        traceback.print_exc()
        return

    # ---- Steps 6-7: Sample query, then interactive mode ----
    print(f"\nRunning sample query:\n> {SAMPLE_QUESTION}\n")
    try:
        result = answer_question(vs, SAMPLE_QUESTION, settings)
    except Exception as e:
        print("\n[ERROR] Could not generate an answer via Azure OpenAI chat deployment.")
        print(f"Details: {e}")
        print("Check AZURE_OPENAI_CHAT_DEPLOYMENT in .env. See README.md -> Troubleshooting.")
        return

    print(format_retrieved_chunks(result["retrieved_chunks"]))
    print("\nAnswer:")
    print(result["answer"])
    append_retrieval_result(os.path.join(OUTPUTS_DIR, "retrieval_results.txt"), result)

    print("\n" + "=" * 50)
    print("Interactive mode -- ask further questions about the loaded PDFs.")
    print("Type 'exit' to quit.")
    print("=" * 50)

    while True:
        try:
            question = input("\nEnter your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not question:
            continue
        if question.lower() in ("exit", "quit"):
            print("Exiting.")
            break

        try:
            result = answer_question(vs, question, settings)
        except Exception as e:
            print(f"[ERROR] {e}")
            continue

        print(format_retrieved_chunks(result["retrieved_chunks"]))
        print("\nAnswer:")
        print(result["answer"])

        sources = sorted({
            f"{c['source_file']}" + (f" — Page {c['page_number']}" if c.get("page_number") else "")
            for c in result["retrieved_chunks"]
        })
        print("\nSources:")
        for i, s in enumerate(sources, start=1):
            print(f"  {i}. {s}")

        append_retrieval_result(os.path.join(OUTPUTS_DIR, "retrieval_results.txt"), result)


if __name__ == "__main__":
    main()
