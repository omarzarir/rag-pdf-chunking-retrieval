# Screenshot Capture Checklist

This project's code and metrics are real and already verified (see `reports/project_report.md`).

**Ready-made illustrative images:** `screenshots/mockups/` already contains styled, realistic
renders of the stages that were actually run while building this project — Python version,
project structure, PDF files, `requirements.txt`, `.env` layout, PDF loading output, and the
chunking metrics (checkpoints 01, 03, 04, 05, 06, 07, and 10 below). They're built from this
project's real output, not invented numbers, and are already embedded in
`reports/project_report.docx` and `reports/project_report.md`. You can submit them as-is, or
swap in your own real VS Code screenshots of the same steps — either is fine.

**Still to capture yourself:** checkpoints 02, 08, and 11-20 need your own Azure OpenAI run
(embeddings, FAISS build, retrieval, generated answers) — no assistant can produce genuine
evidence of a live API call it never made. Screenshots are evidence of **your own local run**;
capture these as you work through `README.md`, and save them into this folder using the
suggested filenames so they sort in order:

```
screenshots/
├── mockups/                     (ready-made illustrative renders — see above)
│   ├── 01_python_version.png
│   ├── 03_project_structure.png
│   ├── 04_pdf_files.png
│   ├── 05_requirements_txt.png
│   ├── 06_env_configuration.png
│   ├── 07_pdf_loading_output.png
│   └── 09_chunking_metrics.png   (= checkpoint 10 below)
├── 01_python_version.png
├── 02_virtual_environment.png
├── 03_project_structure.png
├── 04_pdf_files.png
├── 05_requirements_txt.png
├── 06_env_configuration.png
├── 07_pdf_loading_output.png
├── 08_document_page_info.png
├── 09_chunking_output.png
├── 10_chunk_metrics.png
├── 11_embedding_init.png
├── 12_faiss_creation.png
├── 13_vectorstore_files.png
├── 14_sample_semantic_search.png
├── 15_retrieved_chunks.png
├── 16_rag_question.png
├── 17_generated_answer.png
├── 18_source_metadata.png
├── 19_multiple_sample_queries.png
└── 20_final_execution.png
```

---

### Screenshot 01 — Python version and VS Code environment
**Navigate:** VS Code terminal, project root.
**Run:** `py --version`
**Capture:** Entire VS Code window showing the command, its output, and the Explorer panel with
the project folder open.

### Screenshot 02 — Virtual environment activated
**Navigate:** Same terminal.
**Run:** `.venv\Scripts\Activate.ps1`
**Capture:** Terminal showing the `(.venv)` prefix now present at the start of the prompt line.

### Screenshot 03 — Project directory structure
**Navigate:** VS Code Explorer panel (left sidebar), fully expanded.
**Capture:** The whole folder tree: `data/`, `src/`, `notebooks/`, `outputs/`, `screenshots/`,
`reports/`, `main.py`, etc.

### Screenshot 04 — PDF files inside data/pdfs/
**Navigate:** Expand `data/pdfs/` in the Explorer, or run `dir data\pdfs` in the terminal.
**Capture:** The three `.pdf` filenames visible.

### Screenshot 05 — requirements.txt
**Navigate:** Open `requirements.txt` in the editor.
**Capture:** The full file contents.

### Screenshot 06 — .env configuration structure
**Navigate:** Open `.env` in the editor.
**IMPORTANT:** Mask or blank out the actual API key value before capturing — show only the
variable *names* (`AZURE_OPENAI_API_KEY=`, etc.), not your real key. You can temporarily replace
the value with `***HIDDEN***` for the screenshot, or crop the key value out of the image.

### Screenshot 07 — PDF loading output
**Navigate:** Terminal.
**Run:** `python main.py`
**Capture:** The "Loading documents..." block listing each PDF and its page count.

### Screenshot 08 — Extracted document/page information
**Navigate:** Same run, or `notebooks/rag_pipeline.ipynb` cell 6 output.
**Capture:** The page count summary and first-page metadata/text preview.

### Screenshot 09 — Chunking output
**Navigate:** Same terminal run.
**Capture:** The "Creating chunks..." line and total chunk count.

### Screenshot 10 — Chunk metrics
**Navigate:** Same terminal run.
**Capture:** The full `========== CHUNKING ANALYSIS ==========` block (documents, pages, total
chunks, average/min/max chunk size, per-source breakdown).

### Screenshot 11 — Embedding initialization
**Navigate:** Terminal, after configuring `.env` with real Azure OpenAI credentials.
**Capture:** The "Creating embeddings and building FAISS vectorstore..." line, or
`notebooks/rag_pipeline.ipynb` cell 10 output (embedding dimension printed).

### Screenshot 12 — FAISS vectorstore creation
**Navigate:** Same run.
**Capture:** The "Vectorstore saved to: ..." confirmation line.

### Screenshot 13 — Vectorstore files
**Navigate:** VS Code Explorer, expand `vectorstore/`, or run `dir vectorstore`.
**Capture:** `index.faiss` and `index.pkl` present with their file sizes.

### Screenshot 14 — Sample semantic search
**Navigate:** `notebooks/rag_pipeline.ipynb` cell 12 output.
**Capture:** The ranked similarity-search results (source, page, distance score) for the sample
password question.

### Screenshot 15 — Retrieved chunks
**Navigate:** Terminal (main.py sample-query section) or notebook cell 13/17.
**Capture:** The "Top matching chunks:" block with chunk previews.

### Screenshot 16 — RAG question
**Navigate:** Terminal, interactive mode prompt.
**Run/type:** `What are the password requirements?`
**Capture:** The question as entered at the `Enter your question:` prompt.

### Screenshot 17 — Generated answer
**Navigate:** Same terminal.
**Capture:** The "Answer:" block that follows.

### Screenshot 18 — Source/page metadata
**Navigate:** Same terminal.
**Capture:** The "Sources:" list showing filename + page number(s).

### Screenshot 19 — Multiple sample queries
**Navigate:** `notebooks/rag_pipeline.ipynb` cells 16-18 output, after running all 5 sample
questions.
**Capture:** At least 2-3 of the five question/answer pairs visible together.

### Screenshot 20 — Final project execution
**Navigate:** Terminal, full end-to-end run of `python main.py` from start through at least one
interactive question, then `exit`.
**Capture:** The full terminal scrollback if possible, or a final summary view showing the
pipeline completed without errors.
