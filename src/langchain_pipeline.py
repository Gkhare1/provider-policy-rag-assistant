"""LangChain + LLM version of the assistant.

Same guardrails and knowledge base as the offline pipeline, with:
  - MarkdownHeaderTextSplitter for structure-aware chunking
  - Dense embeddings (local Hugging Face model, no API key needed)
  - FAISS vector store
  - An LCEL chain: retriever -> prompt -> LLM -> parser
  - A relevance threshold that refuses instead of hallucinating

Setup:
    pip install -r requirements-llm.txt
    export ANTHROPIC_API_KEY=...         # or OPENAI_API_KEY with LLM_PROVIDER=openai
    python app.py --mode langchain "How fast must a terminated provider be deactivated in billing?"
"""
import os
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from rag.guardrails import redact, REFUSAL

KB = Path(__file__).resolve().parents[1] / "knowledge_base"

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You answer questions about Westbrook Health's provider data policies. "
     "Use ONLY the context below. If the context does not contain the answer, say you don't know. "
     "Cite every fact with its source in square brackets, e.g. [Billing Provider Deactivation SOP § Timeline]. "
     "Be concise: 1-3 sentences.\n\nContext:\n{context}"),
    ("human", "{question}"),
])


def get_llm():
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=os.getenv("LLM_MODEL", "gpt-4o-mini"), temperature=0)
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(model=os.getenv("LLM_MODEL", "claude-sonnet-5-5"), temperature=0)


def load_documents() -> list[Document]:
    header_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "title"), ("##", "section")])
    size_splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=120)
    docs = []
    for path in sorted(KB.glob("*.md")):
        for d in header_splitter.split_text(path.read_text(encoding="utf-8")):
            d.metadata["doc"] = path.name
            docs.extend(size_splitter.split_documents([d]))
    return [d for d in docs if "section" in d.metadata]


def format_docs(docs: list[Document]) -> str:
    return "\n\n".join(
        f"[{d.metadata.get('title')} § {d.metadata.get('section')}]\n{d.page_content}" for d in docs
    )


class LangChainRAG:
    def __init__(self, k: int = 4, threshold: float = 0.30):
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.store = FAISS.from_documents(load_documents(), embeddings)
        self.k, self.threshold = k, threshold
        self.llm = get_llm()
        # LCEL chain, usable on its own: rag_chain.invoke("question")
        self.rag_chain = (
            {"context": self.store.as_retriever(search_kwargs={"k": k}) | format_docs,
             "question": RunnablePassthrough()}
            | PROMPT | self.llm | StrOutputParser()
        )

    def ask(self, question: str) -> dict:
        clean_q, found = redact(question)                    # never send identifiers to the model
        scored = self.store.similarity_search_with_relevance_scores(clean_q, k=self.k)
        sources = [{"citation": f"{d.metadata.get('title')} § {d.metadata.get('section')}",
                    "score": round(s, 3)} for d, s in scored]
        if not scored or scored[0][1] < self.threshold:      # low confidence -> refuse
            return {"question": clean_q, "answer": REFUSAL, "refused": True, "redacted": found, "sources": sources}
        answer = (PROMPT | self.llm | StrOutputParser()).invoke(
            {"context": format_docs([d for d, _ in scored]), "question": clean_q})
        return {"question": clean_q, "answer": answer, "refused": False, "redacted": found, "sources": sources}
