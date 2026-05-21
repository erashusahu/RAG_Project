"""
RAG Pipeline Module.

Combines a ChromaDB retriever with Gemini via LangChain to produce
answers grounded in YouTube transcript chunks.
"""

from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.config import settings
from backend.embeddings import get_retriever

# Prompt template
RAG_PROMPT_TEMPLATE = """You are a precise assistant for YouTube video Q&A.
Use only the provided transcript context.
If the answer is not present in context, say:
"I couldn't find information about that in this video."

Context:
{context}

Question:
{question}

Answer clearly. Prefer short paragraphs. Do not invent facts.
"""

RAG_PROMPT = PromptTemplate(
    template=RAG_PROMPT_TEMPLATE,
    input_variables=["context", "question"],
)

# LLM singleton
_llm = None


def get_llm() -> ChatGoogleGenerativeAI:
    """Return a cached Gemini LLM instance."""
    global _llm
    if _llm is None:
        _llm = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=settings.LLM_TEMPERATURE,
            convert_system_message_to_human=True,
        )
    return _llm


def get_qa_chain(video_id: str) -> RetrievalQA:
    """Build a RetrievalQA chain for one processed video."""
    retriever = get_retriever(video_id, k=settings.RETRIEVER_K)
    llm = get_llm()

    return RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": RAG_PROMPT},
    )


def ask_question(video_id: str, question: str) -> dict:
    """
    Retrieve context for *question* from the video's vector store,
    then generate an answer with Gemini.
    """
    clean_question = question.strip()
    if not clean_question:
        raise ValueError("Question cannot be empty.")

    qa_chain = get_qa_chain(video_id)
    result = qa_chain.invoke({"query": clean_question})

    source_documents = result.get("source_documents", [])
    source_chunks = [
        {
            "text": doc.page_content,
            "start_time": float(doc.metadata.get("start_time", 0.0)),
        }
        for doc in source_documents
    ]
    answer = result.get("result", "").strip() or "Sorry, I could not generate an answer."

    return {
        "answer": answer,
        "source_chunks": source_chunks,
    }

