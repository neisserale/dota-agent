from pathlib import Path

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

PDF_PATH = Path("data/Notas del parche 7.41c de Dota 2.pdf")
CHROMA_DIR = Path("data/chroma_db")
COLLECTION_NAME = "dota_patch_741c_llama31"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
EMBEDDING_MODEL = "llama3.1"


def _get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=EMBEDDING_MODEL)


def _load_and_split_pdf():
    loader = PyPDFLoader(str(PDF_PATH))
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(docs)


def get_or_create_vector_store() -> Chroma:
    embeddings = _get_embeddings()
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    count = vector_store._collection.count()
    if count == 0:
        print("[RAG] Indexando PDF por primera vez, esto tarda ~1 minuto...")
        chunks = _load_and_split_pdf()
        vector_store.add_documents(chunks)
        print(f"[RAG] Indexados {len(chunks)} fragmentos.")
    else:
        print(f"[RAG] Usando índice existente ({count} fragmentos).")
    return vector_store
