# Building an RAG Pipeline Using PDF Chunking and Retrieval

**Student:** Syed Omar Zarir
**Email:** omar.zarir@gmail.com
**Programme:** Microsoft Applied Agentic AI: Systems Design & Impact
**Project title:** Building an RAG Pipeline Using PDF Chunking and Retrieval

---

## 1. Project Overview

This project implements a Retrieval-Augmented Generation (RAG) pipeline for an **AI-Powered
Enterprise Document Assistant**. The assistant lets an employee ask natural-language questions
about a set of internal company documents (an employee policy manual, an information security
policy, and an IT operations / business continuity report) and get an answer generated from the
most relevant passages of those documents, with sources cited.

## 2. Objectives

- Load multiple PDF documents and convert them into LangChain `Document` objects.
- Split document text into overlapping chunks using `RecursiveCharacterTextSplitter`.
- Generate embeddings for each chunk using an Azure OpenAI embedding model.
- Store and search those embeddings using a FAISS vector index.
- Retrieve the most relevant chunks for a user's question via semantic similarity search.
- Use an Azure OpenAI GPT chat model to generate a grounded answer from the retrieved context.
- Report chunking metrics (total chunks, average/min/max chunk size) and demonstrate retrieval
  with sample queries.

## 3. Architecture

See `reports/project_report.md` (Section 7) for the full Mermaid diagrams. In short:

```
PDF Documents -> PyPDFLoader -> Extracted Pages -> RecursiveCharacterTextSplitter -> Chunks
   -> Azure OpenAI Embeddings -> FAISS Index

User Question -> Embed Question -> FAISS Similarity Search -> Top-k Chunks
   -> Prompt + Retrieved Context -> Azure OpenAI GPT -> Generated Answer + Sources
```

## 4. Technologies

| Purpose            | Technology                                   |
|---------------------|-----------------------------------------------|
| Language            | Python 3.11                                    |
| Editor              | Visual Studio Code                             |
| Orchestration       | LangChain (`langchain`, `langchain-community`, `langchain-openai`, `langchain-text-splitters`) |
| PDF loading         | `PyPDFLoader` (LangChain, backed by `pypdf`)   |
| Chunking            | `RecursiveCharacterTextSplitter`               |
| Embeddings          | Azure OpenAI embedding deployment              |
| Vector database     | FAISS (`faiss-cpu`)                            |
| Generation          | Azure OpenAI GPT chat deployment               |
| Secrets management  | `python-dotenv` + `.env`                       |
| Notebook            | Jupyter (`notebooks/rag_pipeline.ipynb`)       |

## 5. Project Structure

```
rag-pdf-retrieval/
├── data/
│   └── pdfs/
│       ├── employee_policy.pdf
│       ├── information_security_policy.pdf
│       ├── business_continuity_report.pdf
│       ├── customer_support_faq.pdf
│       └── _source_content/        # plain-text source + make_pdfs.py/make_faq_pdf.py used to generate the sample PDFs
├── vectorstore/                    # FAISS index files, created by running the pipeline (git-ignored)
├── src/
│   ├── __init__.py
│   ├── config.py                   # env var loading + pipeline settings
│   ├── document_loader.py          # PyPDFLoader wrapper
│   ├── chunker.py                  # RecursiveCharacterTextSplitter + chunk metrics
│   ├── embeddings.py               # Azure OpenAI embeddings factory
│   ├── vectorstore.py              # FAISS build / save / load
│   ├── retriever.py                # top-k similarity search + formatting
│   └── rag_pipeline.py             # retrieval + GPT generation
├── notebooks/
│   └── rag_pipeline.ipynb          # 20-cell course-required notebook
├── outputs/
│   ├── metrics.txt                 # real chunking metrics, written by main.py
│   └── retrieval_results.txt       # appended each time a query is answered
├── screenshots/                    # you add these -- see checklist below
├── reports/
│   └── project_report.md           # full academic project report
├── .env                            # you create this locally -- never committed
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md                       # this file
└── main.py
```

## 6. Prerequisites

- Python 3.10+ installed (this project was built and tested on Python 3.11).
- Visual Studio Code (recommended) with the Python extension.
- An Azure OpenAI resource with **two deployments**: a chat model (e.g. `gpt-4o-mini`) and an
  embedding model (e.g. `text-embedding-3-small`).

## 7. Installation (Windows 11 + VS Code)

**Step 1 — Check Python is installed**
Open a terminal in VS Code (`` Ctrl+` ``) and run:
```
py --version
```
You should see `Python 3.10` or newer. If not, install Python from python.org and re-open VS Code.

**Step 2 — Get the project onto your machine**
Unzip the submitted project folder (or `git clone` it) to somewhere like `C:\Users\<you>\rag-pdf-retrieval`.

**Step 3 — Open the project in VS Code**
`File -> Open Folder...` and select `rag-pdf-retrieval`.

**Step 4 — Create a virtual environment**
```
python -m venv .venv
```

**Step 5 — Activate it**
PowerShell:
```
.venv\Scripts\Activate.ps1
```
If PowerShell blocks the script, run PowerShell as Administrator once and execute
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then retry. Command Prompt users can
instead run:
```
.venv\Scripts\activate.bat
```
Your prompt should now show `(.venv)` at the start of the line.

**Step 6 — Upgrade pip**
```
python -m pip install --upgrade pip
```

**Step 7 — Install dependencies**
```
pip install -r requirements.txt
```

| Package                     | Why it's needed                                              |
|------------------------------|----------------------------------------------------------------|
| langchain                    | Core orchestration: prompts, chains, runnables                |
| langchain-community           | Community integrations: `PyPDFLoader`, the FAISS vectorstore wrapper |
| langchain-openai              | Azure OpenAI chat + embeddings clients                        |
| langchain-text-splitters      | `RecursiveCharacterTextSplitter`                               |
| langchain-core                | Shared base classes (`Document`, `Embeddings`, prompt templates) |
| faiss-cpu                     | The FAISS vector similarity search library (CPU build)         |
| pypdf                         | PDF parsing engine used under the hood by `PyPDFLoader`        |
| python-dotenv                 | Loads `.env` into environment variables                        |
| openai                        | Underlying OpenAI/Azure OpenAI SDK used by langchain-openai     |
| jupyter                       | Runs `notebooks/rag_pipeline.ipynb`                             |
| reportlab                     | Generates the sample PDFs in `data/pdfs/` (setup utility only)  |

> **Note on versions:** `requirements.txt` pins the exact versions this project was built and
> run against (LangChain 1.x). LangChain moved `RecursiveCharacterTextSplitter` out of
> `langchain.text_splitter` into the standalone `langchain_text_splitters` package during its
> 1.0 restructuring -- this project already uses the current import paths, so you don't need to
> hunt for an older LangChain version to match older tutorials.

## 8. Environment Configuration

1. Copy `.env.example` to `.env`:
   ```
   copy .env.example .env
   ```
2. Open `.env` and fill in your real Azure OpenAI values (see comments in that file for exactly
   where each one comes from in the Azure Portal / Azure AI Foundry).
3. **Never** hardcode API keys directly in source files. `.env` is listed in `.gitignore` so it
   is never committed to version control, and `config.py` reads every credential from the
   environment at runtime via `python-dotenv`.

## 9. PDF Preparation

Four sample PDFs are already included in `data/pdfs/`: three written for this project from
realistic policy content, plus a fourth built from the course's instructor-provided FAQ dataset
(see Section 8 of `reports/project_report.md` for exactly what's real vs. generated):

| File | Purpose |
|------|---------|
| `employee_policy.pdf` | General conduct, confidentiality, and remote-work rules |
| `information_security_policy.pdf` | Passwords, MFA, access control, incident response |
| `business_continuity_report.pdf` | Disaster recovery, backups, BCP activation procedure |
| `customer_support_faq.pdf` | Instructor-provided FAQ dataset (returns, shipping, payments, warranty, order tracking, etc.), rendered to PDF unmodified |

To use your **own** documents instead, drop 2-3 PDFs into `data/pdfs/` and remove the sample
ones (or leave both — the loader picks up every `.pdf` file in that folder automatically).

## 10. Running the Application

```
python main.py
```

What happens, step by step:
1. Loads every PDF in `data/pdfs/` and prints how many pages each one produced.
2. Splits all pages into chunks and prints the chunking analysis block.
3. Writes `outputs/metrics.txt`.
4. If `.env` is configured, generates embeddings, builds the FAISS index, and saves it to
   `vectorstore/`.
5. Runs one built-in sample question end-to-end and prints the retrieved chunks + generated
   answer.
6. Drops into an interactive loop: type a question and press Enter; type `exit` to quit. Every
   answered question is appended to `outputs/retrieval_results.txt`.

If `.env` is **not** yet configured, steps 1-3 still run fully (they need no API key) and the
script stops with a clear message telling you what to configure next — it will not silently
fabricate an answer.

## 11. Example Queries

Six sample questions this project is designed to answer (see `reports/project_report.md`
Section 18 for retrieved-chunk-level detail once you've run the pipeline with your own
credentials):

1. What are the password requirements mentioned in the information security policy?
2. What is the organization's incident response procedure?
3. What are the employee responsibilities for protecting confidential information?
4. What is the business continuity procedure?
5. What security controls are required for remote access?
6. What is the return policy for customers?

## 12. Chunking Metrics (actually computed by running this project)

```
Documents loaded:    4
Pages processed:     11
Total chunks:        29
Average chunk size:  832.2 characters
Minimum chunk size:  50 characters
Maximum chunk size:  997 characters
```

These numbers came from actually running `python main.py` against the four sample PDFs in this
repo with `chunk_size=1000`, `chunk_overlap=150` — they are not estimates. If you swap in your
own PDFs, re-run the pipeline and these numbers will update in `outputs/metrics.txt`.

## 13. FAISS Vectorstore

Once built (requires Azure OpenAI credentials), the index is saved to `vectorstore/` as
`index.faiss` (the vector index) and `index.pkl` (the chunk text + metadata docstore). See
`src/vectorstore.py` for a note on why loading a locally-built index with
`allow_dangerous_deserialization=True` is safe in this project's context, and when it would not
be.

## 14. RAG Workflow

`src/rag_pipeline.py` retrieves the top-k (default 3) most relevant chunks for a question,
builds a context block tagged with each chunk's source file and page number, and sends that
context plus the question to the Azure OpenAI chat deployment with a system prompt that
instructs the model to answer only from the supplied context and to say so when the answer
isn't in it.

## 15. Troubleshooting

**`ModuleNotFoundError`**
Run `pip install -r requirements.txt` inside your activated `.venv`.

**API authentication failure**
Double-check `.env` values without printing your actual key anywhere. You can verify the right
variables are being picked up with (PowerShell):
```
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print([k for k in ['AZURE_OPENAI_API_KEY','AZURE_OPENAI_ENDPOINT','AZURE_OPENAI_API_VERSION','AZURE_OPENAI_CHAT_DEPLOYMENT','AZURE_OPENAI_EMBEDDING_DEPLOYMENT'] if not os.getenv(k)])"
```
An empty list means all five variables are set (their values are not printed).

**PDF not found**
Confirm the files are directly inside `data/pdfs/` (not a subfolder) and end in `.pdf`.

**FAISS installation error (Windows)**
`faiss-cpu` ships prebuilt wheels for common Python versions; if `pip install faiss-cpu` fails,
confirm you're on a 64-bit Python 3.10-3.12 and that pip itself is up to date (Step 6 above).
Avoid mixing a 32-bit Python install with this project.

**Empty chunks**
Usually means a PDF page had no extractable text (e.g. a scanned image page with no OCR layer).
`PyPDFLoader` cannot extract text from pure images — such pages will load with empty
`page_content` and contribute 0-length chunks.

**Poor retrieval quality**
Try adjusting, in that order: query wording (be specific), `TOP_K` in `.env` (try 4-5),
`CHUNK_SIZE`/`CHUNK_OVERLAP` (larger chunks keep more context together but reduce precision),
and finally document quality (very short or very generic source text retrieves poorly no matter
the settings).

**Azure deployment error (`DeploymentNotFound` or similar)**
`AZURE_OPENAI_CHAT_DEPLOYMENT` and `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` must match the
**deployment name** you chose in Azure AI Foundry — not the underlying model name (e.g. your
deployment might be named `gpt4o-prod` even though the base model is `gpt-4o`).

## 16. Security Considerations

- API keys live only in `.env`, which is excluded from version control by `.gitignore`.
- `.env.example` contains placeholders only — never real credentials.
- The sample PDFs contain realistic but entirely fictional company/policy data — no real
  personal or client data is used anywhere in this project.
- Retrieved document text is passed into the GPT prompt as untrusted context; a real production
  system ingesting documents from less-trusted sources should be mindful of prompt-injection
  content hidden inside a PDF (e.g. text instructing the model to ignore its system prompt) and
  should not grant the LLM any tool access that acting on such an instruction could abuse.
- Loading a saved FAISS index uses `allow_dangerous_deserialization=True`; this is only safe
  because this project only ever loads an index it built itself locally (see `src/vectorstore.py`).
- This project does not implement user authentication or per-document access control — every
  chunk in the index is retrievable by any question. A production deployment serving multiple
  users with different access levels would need document-level or chunk-level access filtering.

## 17. Future Improvements

- Hybrid search (combine keyword/BM25 search with vector search) for queries that hinge on an
  exact term or number.
- A reranking step (cross-encoder) applied to the top-k results before they reach the prompt.
- Metadata filtering (e.g. restrict retrieval to one document) for narrower questions.
- A held-out evaluation set of question/answer pairs to measure retrieval and answer quality
  over time.
- Inline citations rendered as clickable links in a web UI rather than plain text tags.
- A simple web front end (e.g. Streamlit) instead of the CLI.
- Basic authentication and per-document access control for a multi-user deployment.
- Cloud deployment (e.g. Azure App Service / Container Apps) with the vectorstore rebuilt on a
  schedule as source documents change.
- Monitoring/logging of query latency, retrieval scores, and token usage.

## 18. Author

Syed Omar Zarir — omar.zarir@gmail.com
Microsoft Applied Agentic AI: Systems Design & Impact
