import os, hashlib
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_core.documents import Document

DB_DIR="vector_db"
CACHE=os.path.join(DB_DIR,"hash.txt")

IGNORE={".png",".jpg",".exe",".zip",".pdf",".mp4",".dll"}

def get_hash(p):
    h=hashlib.md5()
    for r,_,fs in os.walk(p):
        for f in fs:
            if os.path.splitext(f)[1] in IGNORE: continue
            try:
                with open(os.path.join(r,f),"rb") as file:
                    for c in iter(lambda:file.read(8192),b""):
                        h.update(c)
            except: pass
    return h.hexdigest()

def load_docs(p):
    docs=[]
    for r,_,fs in os.walk(p):
        for f in fs:
            if os.path.splitext(f)[1] in IGNORE: continue
            try:
                full=os.path.join(r,f)
                txt=open(full,"r",encoding="utf-8").read().strip()
                if txt:
                    docs.append(Document(page_content=txt,metadata={"source":os.path.relpath(full,p)}))
            except: pass
    return docs

def process_repo(p):
    os.makedirs(DB_DIR,exist_ok=True)
    h=get_hash(p)

    if os.path.exists(CACHE):
        if open(CACHE).read()==h:
            return True

    docs=load_docs(p)
    if not docs: return False

    sp=RecursiveCharacterTextSplitter(chunk_size=800,chunk_overlap=100)
    split=sp.split_documents(docs)

    emb=OllamaEmbeddings(model="nomic-embed-text")
    db=FAISS.from_documents(split,emb)
    db.save_local(DB_DIR)

    open(CACHE,"w").write(h)
    return True