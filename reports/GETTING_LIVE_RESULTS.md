# How to Get the Live (Azure-Dependent) Results and Screenshots

This covers the parts of the project that could not be run without your own Azure OpenAI
account: checkpoints **02, 08, 11-20** in `screenshots/CHECKLIST.md` — embeddings, the FAISS
build, retrieval scores, and generated answers. Everything else (code, sample PDFs, chunking
metrics, diagrams, mockup screenshots 01/03/04/05/06/07/10) is already done and verified.

---

## Part A — Get an Azure OpenAI resource (one-time setup)

You need an Azure subscription with two things deployed in it: a **chat model** (e.g.
`gpt-4o-mini`) and an **embedding model** (e.g. `text-embedding-3-small`). If you already have
an Azure OpenAI resource with both deployed, skip to Part B.

1. **Get an Azure subscription**, if you don't have one: [azure.microsoft.com/pricing/purchase-options/azure-account](https://azure.microsoft.com/pricing/purchase-options/azure-account).
   New accounts typically get a free credit; if you're a student, check whether "Azure for
   Students" is available to you — it doesn't need a credit card.

2. **Create the Azure OpenAI resource:**
   - Sign in at [portal.azure.com](https://portal.azure.com)
   - **Create a resource** → search **"Azure OpenAI"** → **Create**
   - Fill in: Subscription, Resource group (create new is fine), Region, a Name for the
     resource, Pricing tier (Standard)
   - Network tab: leave the default ("Allow all networks") unless your institution requires
     otherwise
   - **Review + submit** → **Create** → once done, **Go to resource**

3. **Deploy your two models:**
   - Go to [ai.azure.com](https://ai.azure.com) (Microsoft Foundry)
   - Find your new resource → **Deployments** → **+ Deploy model** → **Deploy base model**
   - Deploy a chat model, e.g. `gpt-4o-mini` — give it a deployment name (default is fine, or
     name it something like `gpt4o-mini-rag`, whatever you use goes in `.env`)
   - Repeat, deploying an embedding model, e.g. `text-embedding-3-small`
   - Wait until both show status **Succeeded**

4. **Copy your credentials** (you'll paste these into `.env`):
   - In Foundry, open the deployment → the detail page shows the **endpoint** and **API key**
   - Note down: the endpoint URL, the key, the API version shown there, and the two
     **deployment names** you chose in step 3 (not the underlying model names)

Sources: [Create and deploy an Azure OpenAI resource](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/create-resource?view=foundry-classic), [Deploy models in the Foundry portal](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/deploy-models-openai)

---

## Part B — Local project setup

In VS Code, terminal open in the `rag-pdf-retrieval` folder:

```
python -m venv .venv
.venv\Scripts\Activate.ps1          <- take Screenshot 02 here: prompt now shows (.venv)
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` in VS Code and fill in the 5 values from Part A step 4:

```
AZURE_OPENAI_API_KEY=<your real key>
AZURE_OPENAI_ENDPOINT=<your real endpoint>
AZURE_OPENAI_API_VERSION=<the version shown in Foundry>
AZURE_OPENAI_CHAT_DEPLOYMENT=<your chat deployment name>
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=<your embedding deployment name>
```

Save it. **Never share this file or paste its contents anywhere** (including back to me) —
mask the key before Screenshot 06 if you retake it.

---

## Part C — Run it and capture each remaining screenshot

Run the whole thing end to end:

```
python main.py
```

This will: load the PDFs → chunk them → print metrics (already verified) → **now continue
past where it stopped before** → generate embeddings → build FAISS → answer the built-in
sample question → drop into interactive mode.

Map of what to capture, in order, as it scrolls past:

| # | What you'll see | Capture it as |
|---|---|---|
| 08 | (optional, from the notebook) page metadata printed in cell 6 | `08_document_page_info.png` |
| 11 | `Creating embeddings and building FAISS vectorstore...` | `11_embedding_init.png` |
| 12 | `Vectorstore saved to: ...` | `12_faiss_creation.png` |
| 13 | Run `dir vectorstore` in a new terminal tab — shows `index.faiss` + `index.pkl` | `13_vectorstore_files.png` |
| 14 | Open the notebook, run cell 12 (similarity search) — ranked results with scores | `14_sample_semantic_search.png` |
| 15 | The `Top matching chunks:` block after the sample question runs | `15_retrieved_chunks.png` |
| 16 | At the `Enter your question:` prompt, type: `What are the password requirements?` | `16_rag_question.png` |
| 17 | The `Answer:` block that follows | `17_generated_answer.png` |
| 18 | The `Sources:` list under it | `18_source_metadata.png` |
| 19 | In the notebook, run cells 16-18 (all 5 sample questions) — capture 2-3 Q/A pairs together | `19_multiple_sample_queries.png` |
| 20 | Full terminal scrollback after typing `exit`, or the whole session | `20_final_execution.png` |

For the notebook cells: open `notebooks/rag_pipeline.ipynb` in VS Code, select the Python
kernel from your `.venv`, and run cells 10 through 18 in order (Run All from cell 10 onward
works too, since cells 1-9 are already executed and saved).

Save every image into `screenshots/` using the filenames above so they sort correctly.

---

## Part D — Finish the report

1. Open `reports/project_report.md` (or the `.docx`), and fill in **Section 18** with the real
   retrieved chunks and generated answers the notebook just printed for the 5 sample questions.
2. Insert the 10 new screenshots into the report under the sections noted in Section 19.
3. Update `outputs/metrics.txt` and `outputs/retrieval_results.txt` are already being written
   automatically by `main.py` as you go — no action needed there.
4. Run through `reports/FINAL_SUBMISSION_GUIDE.md`'s validation checklist, then zip.

**If you want help styling the new screenshots** to match the look of the ones already in the
report (dark terminal window, same font/format), paste me the real text output for any of
checkpoints 11-20 and I'll render it into a matching image the same way I did for 01/03/04/05/
06/07/10 — using your actual output, not invented text.
