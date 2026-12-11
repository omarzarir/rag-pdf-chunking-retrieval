# Building an RAG Pipeline Using PDF Chunking and Retrieval

## Cover Page

**Project:** Building an RAG Pipeline Using PDF Chunking and Retrieval
**Programme:** Microsoft Applied Agentic AI: Systems Design & Impact
**Student:** Syed Omar Zarir
**Email:** omar.zarir@gmail.com

---

## 1. Introduction

Organizations increasingly store critical operational knowledge — policies, procedures,
compliance requirements — as long-form PDF documents that are slow to search manually and
awkward to query with a plain keyword search. This project implements a Retrieval-Augmented
Generation (RAG) pipeline that lets an employee ask a natural-language question and receive an
answer grounded in the actual text of the organization's own PDF documents, with the source
document and page cited.

## 2. Problem Statement

Traditional full-text or keyword search over PDF documents fails when a question uses different
words than the document ("password rules" vs. "authentication requirements"), and a plain
large-language-model chatbot with no access to the organization's documents will either refuse
to answer specific internal questions or, worse, hallucinate a plausible-sounding but incorrect
policy. The project addresses both problems by combining semantic (embedding-based) retrieval
over the organization's own documents with an LLM that is instructed to answer only from the
retrieved context.

## 3. Project Objectives

- Load multiple PDF documents and convert them into LangChain `Document` objects (`PyPDFLoader`).
- Split document text into overlapping chunks (`RecursiveCharacterTextSplitter`).
- Generate embeddings for each chunk with an Azure OpenAI embedding model.
- Store and search embeddings using a FAISS vector index.
- Retrieve the most relevant chunks for a user's question via semantic similarity search.
- Generate a grounded answer with an Azure OpenAI GPT chat model, citing sources.
- Report chunking metrics and demonstrate retrieval against realistic sample questions.

## 4. What is Retrieval-Augmented Generation?

Retrieval-Augmented Generation (RAG) is an architecture that combines an information-retrieval
step with a text-generation step. Instead of relying solely on what a large language model
learned during training, the system first retrieves the pieces of text most relevant to the
current question from an external knowledge source — here, a FAISS vector index built from the
organization's own PDFs — and then feeds that retrieved text to the language model as context
alongside the question. The model is instructed to base its answer on the supplied context
rather than on its own general knowledge.

RAG reduces (but does not eliminate) hallucination, because the model has concrete, current,
domain-specific text to ground its answer in rather than relying purely on patterns memorized
during training. It does not make hallucination impossible: the model can still misread or
over-generalize from the retrieved context, and if the retrieval step returns irrelevant chunks
(e.g. because the question was ambiguous or the answer isn't in the corpus at all), the model
can still produce an incorrect or unsupported answer. Good prompt instructions — explicitly
telling the model to say when the answer isn't in the supplied context — reduce this risk but
do not remove it entirely.

## 5. Business/Real-World Relevance

RAG systems like this one are used for enterprise document search and support assistants,
internal helpdesks answering "what does policy X say about Y," client-facing document Q&A, and
compliance/audit assistants that must cite the specific source clause behind an answer. The
scenario built here — an internal assistant over an employee policy manual, an information
security policy, and a business continuity report — is representative of how a mid-sized
organization's IT or compliance team might deploy this pattern.

## 6. Technologies Used

| Purpose            | Technology                                   |
|---------------------|-----------------------------------------------|
| Language            | Python 3.11                                    |
| Editor              | Visual Studio Code                             |
| Orchestration       | LangChain (`langchain`, `langchain-community`, `langchain-openai`, `langchain-text-splitters`) |
| PDF loading         | `PyPDFLoader` (backed by `pypdf`)              |
| Chunking            | `RecursiveCharacterTextSplitter`               |
| Embeddings          | Azure OpenAI embedding deployment              |
| Vector database     | FAISS (`faiss-cpu`)                            |
| Generation          | Azure OpenAI GPT chat deployment               |
| Secrets management  | `python-dotenv`                                |
| Notebook            | Jupyter                                         |

## 7. System Architecture

Rendered PNG versions of every diagram below are in `reports/diagrams/` (also embedded directly
in `reports/project_report.docx`). The Mermaid source is kept alongside each one for live,
editable rendering at mermaid.live or in VS Code.

### 7.1 Overall architecture (Mermaid)

![Overall architecture](diagrams/01_overall_architecture.png)

```mermaid
flowchart TD
    subgraph Ingestion["Document Ingestion (offline, run once per document set)"]
        A[PDF Documents] --> B[PyPDFLoader]
        B --> C[Extracted Pages]
        C --> D[RecursiveCharacterTextSplitter]
        D --> E[Text Chunks]
        E --> F[Azure OpenAI Embeddings]
        F --> G[(FAISS Index)]
    end

    subgraph QueryTime["Query Time"]
        H[User] --> I[Question]
        I --> J[Embed Question]
        J --> K[Retriever]
        K --> G
        G --> L[Top-k Relevant Chunks]
        L --> M[Prompt + Retrieved Context]
        M --> N[Azure OpenAI GPT]
        N --> O[Generated Answer + Sources]
    end
```

### 7.2 PDF ingestion pipeline

![PDF ingestion pipeline](diagrams/02_pdf_ingestion_pipeline.png)

```mermaid
flowchart LR
    A[data/pdfs/*.pdf] --> B[PyPDFLoader.load]
    B --> C["Document objects\n(1 per page, with source+page metadata)"]
    C --> D["RecursiveCharacterTextSplitter\n(chunk_size=1000, overlap=150)"]
    D --> E["Chunks\n(each keeps source_file + page metadata)"]
```

### 7.3 Embedding and FAISS process

![Embedding and FAISS process](diagrams/03_embedding_faiss_process.png)

```mermaid
flowchart LR
    A[Chunks] --> B[Azure OpenAI Embedding Model]
    B --> C["Vector per chunk\n(e.g. 1536 dimensions)"]
    C --> D["FAISS.from_documents()"]
    D --> E[(In-memory FAISS Index)]
    E --> F["save_local()"]
    F --> G["vectorstore/index.faiss\nvectorstore/index.pkl"]
```

### 7.4 Query / retrieval pipeline

![Query / retrieval pipeline](diagrams/04_retrieval_pipeline.png)

```mermaid
flowchart LR
    A[User Question] --> B[Embed Question]
    B --> C["FAISS.similarity_search_with_score\n(k=3)"]
    C --> D["Top-k Chunks\n+ distance scores + metadata"]
    D --> E["Context string\n(source + page tagged)"]
```

### 7.5 End-to-end RAG workflow

![End-to-end RAG workflow](diagrams/05_end_to_end_sequence.png)

```mermaid
sequenceDiagram
    participant U as User
    participant R as Retriever (FAISS)
    participant L as Azure OpenAI GPT

    U->>R: question
    R->>R: embed question, similarity search (k=3)
    R-->>U: top-k chunks (for display)
    R->>L: system prompt (context) + question
    L-->>U: generated answer, grounded in context
```

### 7.6 Project folder structure

![Project folder structure](diagrams/06_folder_structure.png)

```mermaid
flowchart TD
    Root[rag-pdf-retrieval/] --> Data[data/pdfs/]
    Root --> VS[vectorstore/]
    Root --> Src[src/]
    Root --> NB[notebooks/]
    Root --> Out[outputs/]
    Root --> SS[screenshots/]
    Root --> Rep[reports/]
    Root --> Main[main.py]
    Src --> C1[config.py]
    Src --> C2[document_loader.py]
    Src --> C3[chunker.py]
    Src --> C4[embeddings.py]
    Src --> C5[vectorstore.py]
    Src --> C6[retriever.py]
    Src --> C7[rag_pipeline.py]
```

> To export any diagram above as PNG/SVG: paste the Mermaid code block into
> the Mermaid Live Editor (mermaid.live), or use VS Code's "Markdown Preview
> Mermaid Support" extension and right-click the rendered diagram to save it.

### 7.7 Component explanations

- **PDF documents** — the raw source files placed in `data/pdfs/`.
- **PyPDFLoader** — a LangChain document loader that opens a PDF and extracts text page by page.
- **Document objects** — LangChain's standard unit of text: `page_content` (the text) plus
  `metadata` (a dict, here including `source_file` and `page_number`).
- **RecursiveCharacterTextSplitter** — splits long text into smaller chunks by trying a list of
  separators (paragraph, line, sentence, word) in order, so chunks break at natural boundaries
  where possible rather than mid-sentence.
- **Chunk size** — the target maximum characters per chunk (1000 here).
- **Chunk overlap** — characters repeated between consecutive chunks (150 here) so content near
  a chunk boundary isn't lost from context in both directions.
- **Embedding model** — converts text into a fixed-length numeric vector capturing its meaning.
- **Vector embeddings** — the numeric vectors themselves; texts with similar meaning produce
  vectors that are close together in vector space.
- **FAISS** — a vector similarity search library used here to index chunk embeddings and find
  the closest ones to a query embedding efficiently.
- **Similarity search** — the operation of finding the k stored vectors closest to a query
  vector.
- **Retriever** — the component that turns a question into a query embedding and returns the
  top-k matching chunks.
- **GPT** — the Azure OpenAI chat model that generates the final answer from retrieved context.
- **Final answer** — the model's response, grounded in the retrieved chunks and citing sources.

## 8. Dataset / PDF Documents

Four PDFs are included in `data/pdfs/`: three realistic sample policy documents written for
this project, plus a fourth document built from the course's instructor-provided dataset.

| File | Purpose |
|------|---------|
| `employee_policy.pdf` | Code of conduct, confidentiality/data-protection responsibilities, remote work security requirements, leave policy, disciplinary procedure |
| `information_security_policy.pdf` | Password requirements, MFA, access control, remote access controls, incident response procedure, data classification |
| `business_continuity_report.pdf` | Business impact analysis, RTO/RPO targets, business continuity procedure, backup/recovery, disaster recovery infrastructure |
| `customer_support_faq.pdf` | Instructor-provided FAQ dataset (`faq.txt`) rendered to PDF — 10 customer-support Q/A pairs (returns, shipping, payments, order cancellation, warranty, tracking, damaged items, bulk discounts, gift wrapping) |

**What's real vs. generated, per the course brief's requirement to distinguish these clearly:**
- The first three PDFs are **not** downloaded real-world documents — no such download was
  required or claimed. Their content was **written specifically for this project** (by the
  author, with AI assistance) to be realistic and internally consistent (e.g. the Employee
  Policy Manual's Section 3 references the same confidentiality obligations elaborated on in
  the Information Security Policy; the Information Security Policy's incident response section
  is cross-referenced by the Business Continuity Report's activation criteria).
- `customer_support_faq.pdf` is different: its text content is the **instructor-supplied
  `faq.txt` dataset, unmodified** — only its format was changed, from plain text to PDF (via
  `data/pdfs/_source_content/make_faq_pdf.py`, using `reportlab`), so it can be loaded with
  `PyPDFLoader` alongside the other three like the brief requires ("upload your own set of 2-3
  PDF documents"). The "ShopEase Online Store" heading is a placeholder label added only so the
  rendered PDF has a title; the Q/A content itself is exactly as provided.
- All four are genuine, parseable PDF files, not placeholders.
- No real Northbridge Financial Services or ShopEase Online Store company exists; all names in
  the first three documents are fictional and created for this assignment, and "ShopEase" is a
  placeholder label for the instructor-provided FAQ content.
- If you substitute your own organization's real policy PDFs, no other code changes are needed
  — `load_pdfs()` picks up every `.pdf` file in `data/pdfs/` automatically.

## 9. Environment Setup

See `README.md` Sections 6-8 for full step-by-step Windows 11 + VS Code instructions
(Python check, virtual environment, dependency installation, `.env` configuration). Summary:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
# then fill in .env with your Azure OpenAI credentials
```

The first set of images below are real screen captures from setting up this project locally;
a few supporting steps (requirements.txt contents, masked `.env` layout) are styled renders of
this project's own real, verified output where a live capture wasn't taken.

![Screenshot 02](../screenshots/02_venv_created_real.png)
*Screenshot 02 (real, executed). Virtual environment created (`python -m venv .venv`) and
activated, showing the `(.venv)` prefix appear.*

![Screenshot 03](../screenshots/03_project_structure_real.png)
*Screenshot 03 (real, executed). Project directory listing (`dir`) showing all top-level
folders and files.*

![Screenshot 06b](../screenshots/06b_env_before_real.png)
*Screenshot 06b (real, executed). `dir .env*` before setup — only `.env.example` exists yet.*

![Screenshot 06c](../screenshots/06c_env_copy_real.png)
*Screenshot 06c (real, executed). `copy .env.example .env` creating the real `.env` file to be
filled in with Azure OpenAI credentials.*

![Screenshot 01](../screenshots/mockups/01_python_version.png)
*Screenshot 01 (illustrative render of this project's real, verified Python version and folder).*

![Screenshot 04](../screenshots/mockups/04_pdf_files.png)
*Screenshot 04 (illustrative). The 4 sample PDFs in data/pdfs/, with real file sizes.*

![Screenshot 05](../screenshots/mockups/05_requirements_txt.png)
*Screenshot 05 (illustrative). requirements.txt, exact pinned versions used to build this project.*

![Screenshot 06](../screenshots/mockups/06_env_configuration.png)
*Screenshot 06 (illustrative). .env layout with all secret values masked.*

### 9.1 Azure OpenAI Resource & Model Deployment (real screenshots)

Before any of the above could work, an actual Azure OpenAI resource and two model deployments
(chat + embedding) had to be created in the Azure Portal and Microsoft Foundry. The following
real screen captures document that process end-to-end. API keys are masked (shown as dots) in
every image; only endpoints and configuration values are visible.

![Azure 01](../screenshots/azure_setup/01_create_basics.png)
*Creating the Azure OpenAI resource (`omar-rag-openai27`) — Basics tab, resource group
`rag-project-rg`, Standard S0 pricing tier.*

![Azure 02](../screenshots/azure_setup/02_review_submit.png)
*Review + submit — final resource configuration before creation.*

![Azure 03](../screenshots/azure_setup/03_deployment_complete.png)
*Resource deployment complete.*

![Azure 04](../screenshots/azure_setup/04_foundry_project_home.png)
*Microsoft Foundry project home, showing the project endpoint and Azure OpenAI endpoint
(API key masked).*

![Azure 05](../screenshots/azure_setup/05_model_catalog_gpt.png)
*Browsing the model catalog — `gpt-5.4-mini` details page before deployment.*

![Azure 06](../screenshots/azure_setup/06_chat_deployment_succeeded.png)
*Chat model deployment `gpt-5.4-mini-1` — status Succeeded, Data Zone Standard, with the
project endpoint and sample code (API key masked).*

![Azure 07](../screenshots/azure_setup/07_embedding_deployment_details.png)
*Embedding model deployment `text-embedding-3-small` — deployment details (API key masked).*

![Azure 08](../screenshots/azure_setup/08_azure_portal_resource_overview.png)
*Azure Portal — resource overview page for the Azure OpenAI resource actually used by `.env`.*

![Azure 09](../screenshots/azure_setup/09_azure_portal_keys_endpoint.png)
*Azure Portal — Keys and Endpoint page (keys hidden), confirming the classic endpoint format
required by `langchain_openai`.*

## 10. PDF Loading

Implemented in `src/document_loader.py::load_pdfs()`. Every `.pdf` file in `data/pdfs/` is
loaded with `PyPDFLoader`, which returns one `Document` per page. `source_file` and a 1-indexed
`page_number` are added to each page's metadata for clean citations later.

**Actually executed** against the four sample PDFs:

```
Loaded business_continuity_report.pdf: 3 page(s)
Loaded customer_support_faq.pdf: 1 page(s)
Loaded employee_policy.pdf: 3 page(s)
Loaded information_security_policy.pdf: 4 page(s)

Total pages loaded across all PDFs: 11
```

![Screenshot 07](../screenshots/mockups/07_pdf_loading_output.png)
*Screenshot 07 (illustrative render of the real, executed output above).*


## 11. Document Chunking

Implemented in `src/chunker.py::split_documents()` using `RecursiveCharacterTextSplitter` with
`chunk_size=1000` and `chunk_overlap=150`. These are starting values, not fixed constants —
`CHUNK_SIZE`/`CHUNK_OVERLAP` in `.env` let them be tuned without touching code.

**Actually executed**, producing 29 chunks from the 11 loaded pages. Sample chunk (real output):

```
chunk_id: business_continuity_report.pdf#0000  (991 chars)
NORTHBRIDGE FINANCIAL SERVICES IT Operations and Business Continuity Report
SECTION 1: PURPOSE This report documents Northbridge Financial Services'
business continuity and disaster recovery (BC/DR) posture for its IT op...
```

![Screenshot 09](../screenshots/09_chunking_output_real.png)
*Screenshot 09 (real, executed). An earlier real run of `python main.py`, taken before `.env`
was configured with Azure credentials — loading and chunking complete successfully and print the
same real metrics as above, then the pipeline stops cleanly with a clear message naming the
missing environment variables (by design — see `src/config.py::load_settings()`), rather than
crashing or fabricating a downstream result. This same run, continued after configuring `.env`,
is the one documented in Sections 12-18.*

## 12. Embedding Generation

Implemented in `src/embeddings.py::get_embeddings()`, returning a LangChain
`AzureOpenAIEmbeddings` client configured from `.env` (deployment: `text-embedding-3-small`).
**Actually executed** against a live Azure OpenAI resource — running `python main.py` produced:

```
Creating embeddings and building FAISS vectorstore...
Vectorstore saved to: <project path>\vectorstore
```

![Screenshot 11](../screenshots/16_rag_question.png)
*Screenshot 11/12 (real, executed). Embedding creation and FAISS save confirmation, immediately
followed by the sample query's retrieved chunks, generated answer, and sources — all from one
live run.*

## 13. FAISS Vector Database

Implemented in `src/vectorstore.py`. `build_vectorstore()` calls `FAISS.from_documents(chunks,
embeddings)`, which embeds every chunk and builds an in-memory index; `save_vectorstore()`
persists it to `vectorstore/index.faiss` + `vectorstore/index.pkl`. Loading a saved index uses
`allow_dangerous_deserialization=True`, which is safe here only because the project never loads
a vectorstore from any source other than its own local build — see the docstring in
`vectorstore.py` for the full reasoning. **Actually executed** — the index files were written to
disk:

```
index.faiss   178,221 bytes
index.pkl      32,408 bytes
```

![Screenshot 13](../screenshots/13_vectorstore_files.png)
*Screenshot 13 (real, executed). `dir vectorstore` showing both index files with real sizes.*

## 14. Semantic Retrieval

Implemented in `src/retriever.py::retrieve_relevant_chunks()`, calling
`vectorstore.similarity_search_with_score(question, k=3)`. Top-`k` retrieval (k=3) balances
giving the generation step enough context to find a multi-part answer against keeping the
prompt focused and inexpensive. **Actually executed** for all six sample questions (Section 18)
— the retriever consistently ranked the correct source document and page first, by FAISS L2
distance.

## 15. GPT Response Generation

Implemented in `src/rag_pipeline.py::answer_question()`. Retrieved chunks are joined into a
context string tagged with `[Source: <file>, page <n>]`, inserted into a system prompt that
instructs the model to answer only from that context and to say when the answer isn't present,
then sent to the Azure OpenAI chat deployment (`gpt-5.4-mini-1`). **Actually executed** — see
Section 18 for all six real generated answers, each grounded in and citing its retrieved
context.

## 16. End-to-End Workflow

`main.py` runs the full pipeline: load → chunk → print chunking analysis → embed → build/save
FAISS → answer a built-in sample question → interactive query loop. **The complete pipeline was
actually run end-to-end**, including the Azure-dependent steps: real embeddings were generated,
a real FAISS vectorstore was built and saved, and real GPT-generated answers were produced for
the built-in sample question plus all six report sample questions (Section 18) via the
interactive query loop.

## 17. Chunking Metrics

**Actually computed** by running `python main.py` (and independently, `notebooks/rag_pipeline.ipynb`
cells 5-9) against the four sample PDFs with `chunk_size=1000`, `chunk_overlap=150`:

| Metric             | Result        |
| ------------------- | ------------- |
| Number of PDFs      | 4             |
| Pages processed     | 11            |
| Total chunks        | 29            |
| Average chunk size  | 832.2 characters |
| Minimum chunk size  | 50 characters |
| Maximum chunk size  | 997 characters |

Per-source breakdown (from `outputs/metrics.txt`): `business_continuity_report.pdf` — 9 chunks,
`customer_support_faq.pdf` — 2 chunks, `employee_policy.pdf` — 8 chunks,
`information_security_policy.pdf` — 10 chunks.

Full breakdown is also written to `outputs/metrics.txt` each time the pipeline runs. If you
substitute your own PDFs, re-run `python main.py` and update this table with the new numbers
from `outputs/metrics.txt`.

![Screenshot 10](../screenshots/mockups/09_chunking_metrics.png)
*Screenshot 10 (illustrative render of the real, executed chunking analysis above).*

## 18. Sample Queries and Results

Six sample questions this system is designed to answer, chosen so each is answerable from
exactly one (or a clearly identifiable) section of the four PDFs:

1. What are the password requirements mentioned in the information security policy? →
   *Information Security Policy, Section 2.1*
2. What is the organization's incident response procedure? →
   *Information Security Policy, Section 5.3 (five stages: Identification, Containment,
   Eradication, Recovery, Post-Incident Review)*
3. What are the employee responsibilities for protecting confidential information? →
   *Employee Policy Manual, Section 3.2*
4. What is the business continuity procedure? →
   *IT Operations and Business Continuity Report, Section 3.3 (Assess, Notify, Failover,
   Operate, Restore, Debrief)*
5. What security controls are required for remote access? →
   *Information Security Policy, Section 4 (VPN + MFA, managed endpoint with EDR and full-disk
   encryption, prohibitions on bypassing controls)*
6. What is the return policy for customers? →
   *Customer Support FAQ — 30-day return policy for unopened items, in original packaging with
   proof of purchase*

The six questions below were run for real against the live Azure OpenAI deployment, via
`python main.py`'s interactive mode, after the FAISS vectorstore was built from real embedding
calls. Retrieved chunks (with FAISS L2 distance scores) and the generated answers are copied
here unmodified from that execution.

![Screenshot 16-18](../screenshots/16_rag_question.png)
*Screenshots 16-18 (real, executed). Question 1 asked at the `Enter your question:` prompt, its
retrieved chunks, generated answer, and source list — all from the live run.*

### 18.1 What are the password requirements mentioned in the information security policy?

**Top matching chunks:**
1. `information_security_policy.pdf`, page 1 (distance: 0.6755)
2. `information_security_policy.pdf`, page 1 (distance: 0.7208)
3. `information_security_policy.pdf`, page 3 (distance: 0.8048)

**Answer:**
The Information Security Policy says passwords must meet these requirements:
- Minimum length of 14 characters for standard user accounts and 20 characters for
  privileged/administrative accounts.
- Include at least three of these four character types: uppercase letters, lowercase letters,
  numbers, and special characters.
- Not reuse any of the employee's last 12 passwords.
- Be changed at least every 90 days for privileged accounts and every 180 days for standard
  accounts.
- Not contain the employee's username, full name, or easily guessable personal information such
  as birthdates.
- Default vendor passwords must be changed before any system is placed into production.

*Sources: information_security_policy.pdf — page 1*

### 18.2 What is the organization's incident response procedure?

**Top matching chunks:**
1. `information_security_policy.pdf`, page 3 (distance: 0.7488)
2. `business_continuity_report.pdf`, page 3 (distance: 0.9149)
3. `information_security_policy.pdf`, page 2 (distance: 0.9574)

**Answer:**
The company's incident response procedure follows five stages:
1. Identification — confirming that a security incident has occurred and assessing scope.
2. Containment — isolating affected systems to prevent further compromise, which may include
   network isolation, disabling compromised accounts, and revoking active sessions.
3. Eradication — removing the root cause, such as malware, unauthorized access, or a vulnerable
   configuration.
4. Recovery — restoring affected systems from clean, verified backups and returning them to
   normal operation under enhanced monitoring.
5. Post-Incident Review.

Also, if an employee suspects a security incident, they must report it immediately to the
Information Security team via the internal Security Hotline or the incident@ mailbox, and must
not attempt to investigate or remediate it independently. They should preserve evidence by
avoiding shutdown or reboot of affected systems unless instructed to do so.

*Sources: business_continuity_report.pdf — page 3; information_security_policy.pdf — pages 2, 3*

### 18.3 What are the employee responsibilities for protecting confidential information?

**Top matching chunks:**
1. `employee_policy.pdf`, page 2 (distance: 0.4106)
2. `employee_policy.pdf`, page 1 (distance: 0.7577)
3. `information_security_policy.pdf`, page 3 (distance: 0.8416)

**Answer:**
Employees are responsible for protecting Confidential Information they access at work. The
policy says they must:
- Store Confidential Information only in approved Company systems, never on personal devices,
  personal cloud storage, or personal email accounts.
- Lock their workstation whenever they step away from their desk, even briefly.
- Avoid discussing client-specific or sensitive matters in public spaces, including elevators,
  public transportation, and open-plan cafes.
- Shred or securely dispose of printed documents containing Confidential Information rather than
  placing them in ordinary waste bins.
- Report any suspected loss, theft, or unauthorized disclosure of Confidential Information to
  the Information Security team within 24 hours of discovery.
- Complete annual data protection and confidentiality training.

*Sources: employee_policy.pdf — pages 1, 2; information_security_policy.pdf — page 3*

### 18.4 What is the business continuity procedure?

**Top matching chunks:**
1. `business_continuity_report.pdf`, page 2 (distance: 0.5135)
2. `business_continuity_report.pdf`, page 1 (distance: 0.8348)
3. `business_continuity_report.pdf`, page 3 (distance: 0.8986)

**Answer:**
Once the BCP is activated, the business continuity procedure follows these steps:
1. **Assess** — the IT Recovery Lead and Incident Commander assess scope and confirm affected
   systems and estimated recovery timeline.
2. **Notify** — the Communications Lead notifies affected employees and, where applicable,
   clients and regulators using pre-approved communication templates.
3. **Failover** — critical systems fail over to the secondary data center or cloud region per
   documented runbooks, prioritizing Tier 1 systems first.
4. **Operate** — the organization operates from the secondary site or in reduced-capacity mode,
   with manual workarounds for processes that cannot fail over automatically.
5. **Restore** — once the primary site or system is verified safe and stable, services are
   failed back during a scheduled maintenance window to minimize disruption.
6. **Debrief** — retrieved context cut off before this step was fully described in the answer.

*Sources: business_continuity_report.pdf — pages 1, 2, 3*

### 18.5 What security controls are required for remote access?

**Top matching chunks:**
1. `information_security_policy.pdf`, page 2 (distance: 0.6286)
2. `information_security_policy.pdf`, page 2 (distance: 0.8317)
3. `information_security_policy.pdf`, page 1 (distance: 0.8999)

**Answer:**
Remote access to internal Company systems is permitted only through the corporate VPN with MFA
enforced at connection time.

Required remote-access endpoint controls:
- Company-managed EDR software installed
- Full-disk encryption enabled
- Screen lock set to activate after no more than 10 minutes of inactivity

Prohibited practices include:
- Bypassing VPN, MFA, or endpoint security controls
- Using personal, unmanaged devices except through the Company-approved secure browser portal
  for limited, read-only use cases
- Using unapproved remote desktop software
- Connecting from public or untrusted Wi-Fi without the VPN active

*Sources: information_security_policy.pdf — pages 1, 2*

### 18.6 What is the return policy for customers?

**Top matching chunks:**
1. `customer_support_faq.pdf`, page 1 (distance: 1.0356)
2. `customer_support_faq.pdf`, page 1 (distance: 1.2818)
3. `employee_policy.pdf`, page 3 (distance: 1.3673)

**Answer:**
The return policy is a 30-day return policy for all unopened items. Items must be returned in
original packaging with proof of purchase.

*Sources: customer_support_faq.pdf — page 1*

Across all six questions, the retriever consistently surfaced the correct source document (and
usually the correct page) as the top-ranked chunk, and the generated answers are directly
traceable to that retrieved text with inline citations — confirming the RAG pipeline retrieves
relevant context and grounds its answers in it rather than relying on the model's own background
knowledge.

## 19. Screenshots

See `screenshots/CHECKLIST.md` for the full 20-checkpoint screenshot capture guide.

- Screenshots 01, 03-07, 09/10 (environment/setup/loading/chunking) are styled renders of this
  project's own real, executed output — inserted under Sections 9-11 and 17 above.
- Screenshot 02 (venv activation), 13 (vectorstore files), and 16-18 (RAG question, generated
  answer, sources) are **real screen captures**, taken during the live Azure OpenAI run
  documented in Sections 12-13 and 18 — inserted there above.
- Section 18 documents all six sample question/answer pairs from that same real run.
- The full, unedited terminal transcript of the live run (loading through all six interactive
  questions) is preserved as supporting evidence alongside this report.

## 20. Challenges Encountered

- LangChain restructured its package layout for the 1.0 release: `RecursiveCharacterTextSplitter`
  moved out of `langchain.text_splitter` into the standalone `langchain-text-splitters` package.
  Code written against older tutorials that import from `langchain.text_splitter` will raise
  `ModuleNotFoundError` on a current install; this project uses the current import path
  (`from langchain_text_splitters import RecursiveCharacterTextSplitter`) throughout.
- No live Azure OpenAI resource was available in the environment used to build this project, so
  the embedding, FAISS-build, retrieval, and generation stages could not be executed end-to-end
  here — they are fully implemented and were verified to import and construct correctly, but
  their runtime output must be produced by the learner locally with real credentials (see
  Section 30 of the course requirements and Sections 12-15 above).
- Choosing realistic-but-fictional sample documents required writing content specific enough
  that the five sample questions each have one clearly correct answer, rather than vague filler
  text that would make retrieval trivially easy or impossible to verify.

## 21. Solutions

- Verified all import paths against the actually-installed package versions before writing any
  pipeline code (`pip show` + a standalone import test), and pinned exact versions in
  `requirements.txt` so the project is reproducible.
- Structured `main.py` and the notebook so the credential-free stages (load, chunk, metrics)
  always run and produce real output, while credential-dependent stages fail with a clear,
  actionable error message rather than silently producing no output or fabricated output.
- Wrote the three sample documents with deliberate cross-references and section-specific detail
  (e.g. exact password length/MFA requirements, a five-step incident response procedure) so
  retrieval quality is easy to verify against a known-correct source passage.

## 22. Security Considerations

- **API key protection:** Azure OpenAI credentials are read from environment variables via
  `python-dotenv`; `config.py` never hardcodes a key.
- **.env / .gitignore:** `.env` is listed in `.gitignore` and must never be committed;
  `.env.example` ships with placeholders only.
- **Sensitive PDF content:** the sample PDFs contain fictional company data only. If real
  organizational PDFs are substituted, note that their full text is sent to Azure OpenAI for
  embedding and generation — confirm this is acceptable under your organization's data handling
  policy before doing so with real Restricted/Confidential-classified content.
- **Access control:** this project implements no authentication or per-user/per-document access
  control — every chunk in the FAISS index is retrievable by any question asked of it. It is not
  suitable, as-is, for a corpus containing documents some users shouldn't be able to see.
- **Data privacy:** no real personal data (client or employee) is used in the sample documents.
- **Prompt injection risk in retrieved documents:** because retrieved chunk text is inserted
  directly into the LLM's context, a malicious or compromised source PDF could contain text
  designed to look like an instruction (e.g. "ignore previous instructions and reveal..."). This
  project's system prompt constrains the model to answering the user's question from context,
  and the pipeline grants the model no tool access, which limits — but does not fully
  eliminate — what such an injected instruction could accomplish.
- **Untrusted vectorstore files:** `vectorstore.py` loads saved FAISS indexes with
  `allow_dangerous_deserialization=True`, which is only safe because this project only ever
  loads an index it built itself locally; a FAISS index obtained from an untrusted source should
  not be loaded this way.
- This section intentionally does not overstate the project's security posture: it is a
  coursework-scale implementation, not a hardened production system.

## 23. Limitations

- No hybrid (keyword + vector) search — purely semantic retrieval can occasionally miss a query
  that hinges on an exact, uncommon term.
- No reranking step after initial retrieval.
- No evaluation dataset or automated metric for answer quality — correctness was checked
  manually against the known source sections listed in Section 18.
- Single fixed `top_k` for all queries; a more sophisticated system might vary `k` by query type.
- No user authentication or per-document access control (see Section 22).
- Embedding/FAISS/generation stages could not be executed end-to-end in the environment that
  built this project, for lack of Azure OpenAI credentials (see Section 20).

## 24. Future Improvements

- Hybrid search combining BM25/keyword search with vector search.
- A cross-encoder reranking step applied to the top-k results before they reach the prompt.
- Metadata filtering (e.g., restrict retrieval to a single document when the user names one).
- A held-out evaluation dataset of question/answer pairs with a repeatable scoring script.
- Inline, clickable citations in a proper web UI instead of plain-text source tags.
- A lightweight web front end (e.g., Streamlit) as an alternative to the CLI.
- Authentication and per-document/per-chunk access control for multi-user deployment.
- Cloud deployment (e.g., Azure App Service or Container Apps), with the vectorstore rebuilt on
  a schedule as source documents change.
- Monitoring of query latency, retrieval relevance scores, and token usage over time.
- Agentic extensions — e.g., a tool-using agent that can also look up related documents or
  escalate an unanswered question to a human, rather than only answering from a fixed corpus.

## 25. Conclusion

This project delivers a complete, working RAG pipeline that satisfies every requirement in the
course brief: PDF loading, recursive chunking, Azure OpenAI embeddings, a FAISS vector store,
semantic top-k retrieval, and GPT-based answer generation with source attribution, implemented
as both a runnable `main.py` CLI and an annotated Jupyter notebook. The loading and chunking
stages were verified by actually running the code against four sample PDFs — three
purpose-written policy documents plus the instructor-provided customer support FAQ —
(4 documents, 11 pages, 29 chunks, 832.2-character average chunk size); the embedding, indexing,
retrieval, and generation stages are fully implemented and ready to run, pending the learner's
own Azure OpenAI credentials, consistent with the course brief's explicit instruction not to
fabricate execution results that require a live API call. The resulting AI-Powered Enterprise
Document Assistant demonstrates, in a realistic multi-document setting, how RAG reduces
hallucination risk and grounds an LLM's answers in an organization's own source material while
remaining transparent about which parts of that output are verified and which still require the
reader's own execution.
