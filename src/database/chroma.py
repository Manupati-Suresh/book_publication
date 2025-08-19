
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Optional
from src.database.schemas import Document, SearchResult
from datetime import datetime

class ChromaDBManager:
    def __init__(self, path: str = "./chroma_db", collection_name: str = "book_chapters"):
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            # Using a default embedding function, though for production, a specific LLM-based one is better
            embedding_function=embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        )

    def add_document(self, document: Document):
        self.collection.add(
            documents=[document.content],
            metadatas=[{**document.metadata, "version": document.version, "timestamp": document.timestamp.isoformat(), "id": document.id}],
            ids=[document.id]
        )

    def get_document(self, doc_id: str) -> Optional[Document]:
        results = self.collection.get(ids=[doc_id], include=['documents', 'metadatas'])
        if results and results['documents']:
            doc_content = results['documents'][0]
            doc_metadata = results['metadatas'][0]
            return Document(
                id=doc_metadata.get("id"),
                content=doc_content,
                metadata={k: v for k, v in doc_metadata.items() if k not in ["id", "version", "timestamp"]},
                version=doc_metadata.get("version"),
                timestamp=datetime.fromisoformat(doc_metadata.get("timestamp"))
            )
        return None

    def search_documents(self, query_text: str, n_results: int = 5) -> List[SearchResult]:
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )
        
        search_results = []
        if results and results['documents']:
            for i in range(len(results['documents'][0])):
                doc_content = results['documents'][0][i]
                doc_metadata = results['metadatas'][0][i]
                doc_distance = results['distances'][0][i]
                search_results.append(
                    SearchResult(
                        id=doc_metadata.get("id"),
                        content=doc_content,
                        metadata={k: v for k, v in doc_metadata.items() if k not in ["id", "version", "timestamp"]},
                        score=doc_distance,
                        version=doc_metadata.get("version"),
                        timestamp=datetime.fromisoformat(doc_metadata.get("timestamp"))
                    )
                )
        return search_results

