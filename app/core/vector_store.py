import os
from typing import List, Dict, Any
from app.config import settings

class VectorStoreManager:
    def __init__(self):
        self.chroma_available = False
        try:
            import chromadb
            os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
            self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
            self.doc_collection = self.client.get_or_create_collection(name="documents")
            self.pattern_collection = self.client.get_or_create_collection(name="patterns")
            self.chroma_available = True
        except Exception:
            self.memory_docs = []
            self.memory_patterns = []

    def add_document_chunks(self, project_id: str, doc_id: str, chunks: List[str], metadatas: List[Dict[str, Any]]):
        if self.chroma_available:
            ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
            full_metadatas = []
            for meta in metadatas:
                m = dict(meta)
                m["project_id"] = project_id
                m["document_id"] = doc_id
                full_metadatas.append(m)
            self.doc_collection.add(
                ids=ids,
                documents=chunks,
                metadatas=full_metadatas
            )
        else:
            for chunk, meta in zip(chunks, metadatas):
                m = dict(meta)
                m["project_id"] = project_id
                m["document_id"] = doc_id
                self.memory_docs.append({"content": chunk, "metadata": m})

    def query_documents(self, project_id: str, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        if self.chroma_available:
            results = self.doc_collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"project_id": project_id}
            )
            output = []
            if results and results.get("documents"):
                docs = results["documents"][0]
                metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
                for d, m in zip(docs, metas):
                    output.append({"content": d, "metadata": m})
            return output
        else:
            return [d for d in self.memory_docs if d["metadata"].get("project_id") == project_id][:n_results]

    def add_pattern(self, pattern_id: str, text_content: str, metadata: Dict[str, Any]):
        if self.chroma_available:
            self.pattern_collection.add(
                ids=[pattern_id],
                documents=[text_content],
                metadatas=[metadata]
            )
        else:
            self.memory_patterns.append({"content": text_content, "metadata": metadata})

    def query_patterns(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        if self.chroma_available:
            results = self.pattern_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            output = []
            if results and results.get("documents"):
                docs = results["documents"][0]
                metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
                for d, m in zip(docs, metas):
                    output.append({"content": d, "metadata": m})
            return output
        else:
            return self.memory_patterns[:n_results]

vector_store = VectorStoreManager()
