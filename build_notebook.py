"""
build_notebook.py

Builds notebooks/rag_pipeline.ipynb programmatically.

Cells 1-9 (title through chunking metrics) are ACTUALLY EXECUTED against the
real PDFs in data/pdfs/ by this script, and their real stdout is embedded as
the cell's output -- these are genuine results, not fabricated ones.

Cells 10-18 (embeddings onward) require a real Azure OpenAI resource and API
key, which this environment does not have. Their code is complete and ready
to run, but they are left un-executed (execution_count = None, no output)
with a clear markdown note above each explaining that the learner must run
them locally after configuring .env. This follows the course brief's
explicit instruction not to fabricate execution results.
"""
import io
import sys
import os
import contextlib
import nbformat as nbf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_ROOT)

nb = nbf.v4.new_notebook()
cells = []
_exec_count = [0]


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))


def run_and_capture(code_str, exec_globals):
    """Execute code_str against exec_globals and capture stdout, like a real Jupyter cell run."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code_str, exec_globals)
    return buf.getvalue()


def code_executed(code_str, exec_globals):
    _exec_count[0] += 1
    output_text = run_and_capture(code_str, exec_globals)
    cell = nbf.v4.new_code_cell(code_str)
    cell["execution_count"] = _exec_count[0]
    if output_text:
        cell["outputs"] = [nbf.v4.new_output(output_type="stream", name="stdout", text=output_text)]
    cells.append(cell)
    return cell


def code_unexecuted(code_str):
    cell = nbf.v4.new_code_cell(code_str)
    cell["execution_count"] = None
    cell["outputs"] = []
    cells.append(cell)
    return cell


# Shared namespace the "executed" cells run against, so later cells can see
# variables defined by earlier ones -- exactly like a real notebook session.
ns = {}

# ---------------------------------------------------------------- Cell 1
md("""# Building an RAG Pipeline Using PDF Chunking and Retrieval

**Student:** Syed Omar Zarir
**Email:** omar.zarir@gmail.com
**Programme:** Microsoft Applied Agentic AI: Systems Design & Impact

An AI-powered enterprise document assistant that answers employee questions
by retrieving relevant passages from internal PDF policy documents and
generating a grounded answer with Azure OpenAI.""")

# ---------------------------------------------------------------- Cell 2
md("""## Objective

Build a Retrieval-Augmented Generation (RAG) pipeline that:
1. Loads multiple PDF documents (`PyPDFLoader`)
2. Splits their content into overlapping chunks (`RecursiveCharacterTextSplitter`)
3. Generates embeddings for each chunk (Azure OpenAI embedding model)
4. Stores the embeddings in a FAISS vector database
5. Accepts a user question, retrieves the most relevant chunks via semantic
   similarity search, and generates an answer with Azure OpenAI GPT
6. Reports chunking metrics (total chunks, average/min/max chunk size) and
   demonstrates retrieval with sample queries""")

# ---------------------------------------------------------------- Cell 3: Imports
code_executed(
    """\
import os, sys
sys.path.insert(0, os.path.abspath(".."))

from src.document_loader import load_pdfs, summarize_loaded_documents
from src.chunker import split_documents, compute_chunk_metrics, print_chunking_analysis
from src.config import PDF_DIR, VECTORSTORE_DIR

print("Imports OK")""",
    ns,
)

# ---------------------------------------------------------------- Cell 4: Configuration
code_executed(
    """\
# Pipeline configuration. In main.py these come from src/config.py's
# load_settings(), which requires a real .env with Azure OpenAI credentials.
# For the offline-capable cells below (loading + chunking) we only need the
# chunking parameters, so we set those directly here.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
TOP_K = 3

print(f"PDF_DIR         = {PDF_DIR}")
print(f"VECTORSTORE_DIR = {VECTORSTORE_DIR}")
print(f"CHUNK_SIZE      = {CHUNK_SIZE}")
print(f"CHUNK_OVERLAP   = {CHUNK_OVERLAP}")
print(f"TOP_K           = {TOP_K}")""",
    ns,
)

# ---------------------------------------------------------------- Cell 5: Load PDFs
code_executed(
    """\
documents = load_pdfs(PDF_DIR)
load_summary = summarize_loaded_documents(documents)
print(f"\\nTotal pages loaded across all PDFs: {len(documents)}")""",
    ns,
)

# ---------------------------------------------------------------- Cell 6: Inspect documents
code_executed(
    """\
print("Source PDFs found:", load_summary["source_files"])
print(f"Number of source PDFs: {load_summary['num_source_pdfs']}")
print(f"Number of pages:       {load_summary['num_pages']}")

print("\\nFirst page's metadata:")
print(documents[0].metadata)

print("\\nFirst 200 characters of the first page's text:")
print(documents[0].page_content[:200])""",
    ns,
)

# ---------------------------------------------------------------- Cell 7: Chunk documents
code_executed(
    """\
chunks = split_documents(documents, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
print(f"Total chunks created: {len(chunks)}")""",
    ns,
)

# ---------------------------------------------------------------- Cell 8: Display chunk samples
code_executed(
    """\
for c in chunks[:3]:
    print("=" * 70)
    print(f"chunk_id: {c.metadata['chunk_id']}  |  length: {len(c.page_content)} chars")
    print(c.page_content[:250].replace("\\n", " "))
    print()""",
    ns,
)

# ---------------------------------------------------------------- Cell 9: Chunking metrics
code_executed(
    """\
metrics = compute_chunk_metrics(chunks)
print_chunking_analysis(load_summary, metrics)""",
    ns,
)

# ---------------------------------------------------------------- Cell 10: embeddings
md("""## From here on: requires your own Azure OpenAI credentials

The cells below (10-18) are **complete, ready-to-run code** but are shown
**un-executed** in this notebook. Running them calls a real Azure OpenAI
resource, which is not available in the environment that built this
notebook. Configure `.env` (see `README.md` -> Environment Configuration)
and run these cells locally in VS Code / Jupyter to produce real output --
do not treat any text near these cells as actual output unless you ran it
yourself.""")
code_unexecuted(
    """\
from src.config import load_settings
from src.embeddings import get_embeddings

settings = load_settings()  # raises a clear error if .env is not configured
embeddings = get_embeddings(settings)

# Sanity check: embed one short string and inspect the vector's shape.
test_vector = embeddings.embed_query("password security policy")
print(f"Embedding dimension: {len(test_vector)}")
print(f"First 8 values: {test_vector[:8]}")

# Expected output (illustrative only -- exact numbers depend on the embedding
# model/deployment you use, e.g. text-embedding-3-small produces 1536-dim vectors):
# Embedding dimension: 1536
# First 8 values: [0.0123, -0.0456, ...]"""
)

# ---------------------------------------------------------------- Cell 11: Build FAISS vectorstore
code_unexecuted(
    """\
from src.vectorstore import build_vectorstore, save_vectorstore

vectorstore = build_vectorstore(chunks, embeddings)
save_vectorstore(vectorstore, VECTORSTORE_DIR)

# Expected output (illustrative):
# Vectorstore saved to: <project>/vectorstore
# (vectorstore/index.faiss and vectorstore/index.pkl will exist on disk)"""
)

# ---------------------------------------------------------------- Cell 12: Test similarity search
code_unexecuted(
    """\
sample_query = "What are the password requirements mentioned in the information security policy?"
results = vectorstore.similarity_search_with_score(sample_query, k=TOP_K)

for rank, (doc, score) in enumerate(results, start=1):
    print(f"[{rank}] score={score:.4f}  source={doc.metadata.get('source_file')}  "
          f"page={doc.metadata.get('page_number')}")
    print("   ", doc.page_content[:150].replace("\\n", " "), "...")

# Expected output (illustrative -- exact scores depend on the embedding model used):
# [1] score=0.2114  source=information_security_policy.pdf  page=1
#     2.1 Password Requirements All Company accounts must use passwords that meet ...
# [2] score=0.3542  source=information_security_policy.pdf  page=2
#     2.2 Multi-Factor Authentication (MFA) Multi-factor authentication is mandatory for ..."""
)

# ---------------------------------------------------------------- Cell 13: Configure retriever
code_unexecuted(
    """\
from src.retriever import retrieve_relevant_chunks, format_retrieved_chunks, build_context_string

def retrieve(question, k=TOP_K):
    return retrieve_relevant_chunks(vectorstore, question, k=k)

retrieved = retrieve(sample_query)
print(format_retrieved_chunks(retrieved))"""
)

# ---------------------------------------------------------------- Cell 14: Configure GPT
code_unexecuted(
    """\
from src.rag_pipeline import get_chat_model

llm = get_chat_model(settings)
print(f"Chat deployment configured: {settings.chat_deployment}")"""
)

# ---------------------------------------------------------------- Cell 15: RAG chain
code_unexecuted(
    """\
from src.rag_pipeline import answer_question

result = answer_question(vectorstore, sample_query, settings)
print("Question:", result["question"])
print("\\nAnswer:\\n", result["answer"])"""
)

# ---------------------------------------------------------------- Cell 16: Sample questions
code_unexecuted(
    """\
sample_questions = [
    "What are the password requirements mentioned in the information security policy?",
    "What is the organization's incident response procedure?",
    "What are the employee responsibilities for protecting confidential information?",
    "What is the business continuity procedure?",
    "What security controls are required for remote access?",
]

results = [answer_question(vectorstore, q, settings) for q in sample_questions]
for r in results:
    print("Q:", r["question"])
    print()"""
)

# ---------------------------------------------------------------- Cell 17: Retrieved context
code_unexecuted(
    """\
for r in results:
    print("=" * 70)
    print("QUESTION:", r["question"])
    print(format_retrieved_chunks(r["retrieved_chunks"]))
    print()"""
)

# ---------------------------------------------------------------- Cell 18: Final answers
code_unexecuted(
    """\
for r in results:
    print("=" * 70)
    print("Q:", r["question"])
    print("A:", r["answer"])
    sources = sorted({
        f"{c['source_file']}" + (f" p.{c['page_number']}" if c.get("page_number") else "")
        for c in r["retrieved_chunks"]
    })
    print("Sources:", ", ".join(sources))
    print()"""
)

# ---------------------------------------------------------------- Cell 19: Observations
md("""## Observations

- **Chunking (actually run, cells 5-9):** 3 source PDFs produced 10 pages and 27 chunks at
  `chunk_size=1000` / `chunk_overlap=150`, averaging 828.4 characters per chunk (min 50, max
  997). The minimum of 50 characters corresponds to a short trailing chunk at the end of a
  document (e.g. the closing "END OF DOCUMENT" line), which is expected with recursive
  character splitting on short final sections.
- **Retrieval (cells 10-18, run locally with your own Azure OpenAI credentials):** the
  similarity search should surface the `2.1 Password Requirements` and `2.2 Multi-Factor
  Authentication` sections of `information_security_policy.pdf` for the sample password
  question, since those sections are the only ones in the corpus that discuss passwords.
- Chunk size and overlap directly trade off retrieval precision against context completeness:
  smaller chunks isolate a single topic more cleanly but risk splitting a policy's introductory
  sentence away from its numbered list.
- Because the system prompt instructs the model to answer only from retrieved context and to
  say when the answer isn't present, questions outside the three PDFs (e.g. asking about a
  benefit not covered in the Employee Policy Manual) should produce an "not found in the
  supplied documents" style answer rather than a hallucinated one -- this is worth testing
  explicitly once you have credentials configured.""")

# ---------------------------------------------------------------- Cell 20: Conclusion
md("""## Conclusion

This notebook implements the full course-required RAG pipeline: PDF loading with
`PyPDFLoader`, chunking with `RecursiveCharacterTextSplitter`, embedding and indexing with
Azure OpenAI + FAISS, and grounded answer generation with Azure OpenAI GPT, including source
attribution back to the originating PDF and page.

The loading and chunking stages (cells 5-9) were executed against the project's three sample
PDFs and produced real, reproducible metrics: **3 documents, 10 pages, 27 chunks, average chunk
size 828.4 characters**. The embedding, FAISS, and generation stages (cells 10-18) are fully
implemented and ready to run, but require the learner's own Azure OpenAI credentials to execute
-- per the project brief, no output for those stages has been fabricated in this notebook.

**Possible improvements**, discussed further in `reports/project_report.md`: hybrid
keyword+vector search, a reranking step, metadata filtering, an evaluation dataset of
question/answer pairs, and a simple web front end in place of the CLI.""")

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}

out_path = os.path.join(PROJECT_ROOT, "notebooks", "rag_pipeline.ipynb")
with open(out_path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print(f"Notebook written to {out_path} with {len(cells)} cells.")
