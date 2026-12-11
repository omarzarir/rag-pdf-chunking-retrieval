"""
rag_pipeline.py

Ties the pieces together: given a built FAISS vectorstore and a question,
retrieve relevant chunks and ask Azure OpenAI's GPT model to answer using
ONLY that retrieved context.
"""
from typing import Dict, Any

from langchain_openai import AzureChatOpenAI
from langchain_community.vectorstores import FAISS

from .config import Settings
from .retriever import retrieve_relevant_chunks, build_context_string

RAG_SYSTEM_PROMPT = """You are an enterprise document assistant for Northbridge Financial \
Services. You answer employee questions using ONLY the context excerpts provided below, \
which were retrieved from the company's internal policy and procedure documents.

INSTRUCTIONS:
- Answer using only the supplied context. Do not use outside knowledge and do not invent \
policy details that are not present in the context.
- If the answer is not contained in the context, say clearly that the supplied documents \
do not contain that information, rather than guessing.
- When you state a specific fact, requirement, or number, mention which source document \
it came from (and the page, if given) using the [Source: ...] tags in the context.
- Be concise and direct. Prefer short paragraphs or a short list over long prose.

CONTEXT:
{context}
"""


def get_chat_model(settings: Settings) -> AzureChatOpenAI:
    """Build the Azure OpenAI chat client used for answer generation."""
    return AzureChatOpenAI(
        azure_deployment=settings.chat_deployment,
        azure_endpoint=settings.azure_endpoint,
        api_key=settings.azure_api_key,
        api_version=settings.azure_api_version,
        temperature=0,  # deterministic, fact-grounded answers rather than creative ones
    )


def answer_question(
    vectorstore: FAISS,
    question: str,
    settings: Settings,
) -> Dict[str, Any]:
    """
    Full retrieval-augmented-generation step for a single question:
      1. Retrieve the top-k relevant chunks from FAISS.
      2. Build a context string with source tags from those chunks.
      3. Send a system prompt (context + instructions) and the question to
         Azure OpenAI's chat model.
      4. Return the answer text plus the retrieved chunks so the caller can
         display sources alongside the answer.
    """
    retrieved = retrieve_relevant_chunks(vectorstore, question, k=settings.top_k)
    context = build_context_string(retrieved)

    llm = get_chat_model(settings)
    messages = [
        ("system", RAG_SYSTEM_PROMPT.format(context=context)),
        ("human", question),
    ]
    response = llm.invoke(messages)

    return {
        "question": question,
        "answer": response.content,
        "retrieved_chunks": retrieved,
    }
