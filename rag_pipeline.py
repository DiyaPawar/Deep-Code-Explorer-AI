from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_ollama import OllamaLLM
import os

DB_DIR="vector_db"
_db=None
_llm=None

def get_db():
    global _db
    if not os.path.exists(DB_DIR):
        raise ValueError("Upload repo first")
    if _db is None:
        _db=FAISS.load_local(DB_DIR,OllamaEmbeddings(model="nomic-embed-text"),allow_dangerous_deserialization=True)
    return _db

def get_llm():
    global _llm
    if _llm is None:
        _llm=OllamaLLM(model="phi")
    return _llm

def ask_question(q,level="Moderate"):
    try:
        db=get_db()
        llm=get_llm()

        docs=db.similarity_search(q,k=2)
        ctx="\n\n".join(d.page_content[:500] for d in docs)

        prompt=f"Explain in {level} level.\nContext:\n{ctx}\nQuestion:{q}"
        return llm.invoke(prompt)

    except Exception as e:
        return f"Error: {str(e)}"

def repo_summary():
    return "Repository processed. Ready."