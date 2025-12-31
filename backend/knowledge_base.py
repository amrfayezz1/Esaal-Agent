"""
Knowledge Base Module
======================
This module handles the ingestion of PDF documents into a vector database (ChromaDB).

HOW IT WORKS:
1. Load PDF → Extract text from each page
2. Split text → Break into smaller chunks (for better search accuracy)
3. Create embeddings → Convert text chunks to numerical vectors
4. Store in ChromaDB → Save vectors for fast similarity search

SIMPLIFIED VERSION:
- Uses ChromaDB's default embedding function (no external API needed for embeddings)
- Only uses Gemini API for chat completions (saving API quota)
"""

import os
import time
from pathlib import Path
from typing import Optional
import hashlib

# LangChain imports for document processing
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ChromaDB for vector storage (uses its own embedding model)
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

# Our config
from config import (
    KNOWLEDGE_BASE_PATH, 
    VECTOR_DB_PATH
)


class KnowledgeBase:
    """
    Manages the knowledge base using ChromaDB for vector storage.
    
    Uses ChromaDB's default embedding function (all-MiniLM-L6-v2) which:
    - Runs locally (no API calls for embeddings)
    - Is fast and accurate for semantic search
    - No rate limits!
    """
    
    # Chunking parameters
    CHUNK_SIZE = 500       # Max characters per chunk
    CHUNK_OVERLAP = 100    # Overlap between chunks
    
    def __init__(self, collection_name: str = "esaal_knowledge"):
        """Initialize the knowledge base."""
        self.collection_name = collection_name
        
        # Initialize ChromaDB with persistent storage
        VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=str(VECTOR_DB_PATH),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Use default embedding function (sentence-transformers)
        # This runs locally - no API calls needed!
        self.embedding_function = embedding_functions.DefaultEmbeddingFunction()
        
        # Get or create collection with embedding function
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "ESAAL company knowledge base"},
            embedding_function=self.embedding_function
        )
        
        print(f"✅ Knowledge Base initialized")
        print(f"   Collection: {self.collection_name}")
        print(f"   Documents in collection: {self.collection.count()}")
        
        # Auto-ingest if empty
        if self.collection.count() == 0:
            print("🚀 Knowledge Base is empty. Auto-ingesting PDF...")
            try:
                self.ingest_pdf()
            except Exception as e:
                print(f"⚠️ Failed to auto-ingest PDF: {e}")
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Generate a hash of the file to detect changes."""
        with open(file_path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]
    
    def ingest_pdf(self, pdf_path: Optional[Path] = None, force: bool = False) -> dict:
        """
        Process a PDF and add it to the knowledge base.
        """
        pdf_path = pdf_path or KNOWLEDGE_BASE_PATH
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        file_hash = self._get_file_hash(pdf_path)
        
        # Check if already ingested
        if not force and self.collection.count() > 0:
            existing = self.collection.get(limit=1, include=["metadatas"])
            if existing["metadatas"] and existing["metadatas"][0].get("file_hash") == file_hash:
                print(f"ℹ️  PDF already ingested (hash: {file_hash}). Use force=True to re-ingest.")
                return {"status": "skipped", "reason": "already_ingested"}
        
        print(f"\n📄 Loading PDF: {pdf_path.name}")
        
        # Step 1: Load PDF
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()
        print(f"   Loaded {len(pages)} pages")
        
        # Step 2: Split into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.CHUNK_SIZE,
            chunk_overlap=self.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        chunks = text_splitter.split_documents(pages)
        print(f"   Split into {len(chunks)} chunks")
        
        # Clear existing data if re-ingesting
        if force or self.collection.count() > 0:
            try:
                self.client.delete_collection(self.collection_name)
            except:
                pass
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "ESAAL company knowledge base"},
                embedding_function=self.embedding_function
            )
        
        # Step 3 & 4: Add to ChromaDB (embeddings generated automatically!)
        print(f"   Generating embeddings and storing in ChromaDB...")
        
        # Prepare all data
        texts = [chunk.page_content for chunk in chunks]
        ids = [f"chunk_{file_hash}_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "source": pdf_path.name,
                "page": chunk.metadata.get("page", 0),
                "file_hash": file_hash,
                "chunk_index": i
            }
            for i, chunk in enumerate(chunks)
        ]
        
        # Add all at once (ChromaDB handles embedding automatically)
        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"\n✅ Ingestion complete!")
        print(f"   Total chunks in knowledge base: {self.collection.count()}")
        
        return {
            "status": "success",
            "pages_loaded": len(pages),
            "chunks_created": len(chunks),
            "file_hash": file_hash
        }
    
    def search(self, query: str, n_results: int = 3) -> list[dict]:
        """
        Search the knowledge base for relevant content.
        """
        if self.collection.count() == 0:
            print("⚠️  Knowledge base is empty. Please ingest documents first.")
            return []
        
        # Search ChromaDB (embedding generated automatically for query)
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results["documents"][0])):
            formatted_results.append({
                "content": results["documents"][0][i],
                "source": results["metadatas"][0][i].get("source", "unknown"),
                "page": results["metadatas"][0][i].get("page", 0),
                "distance": results["distances"][0][i]
            })
        
        return formatted_results
    
    def get_context_for_query(self, query: str, n_results: int = 3) -> str:
        """Get formatted context string for LLM prompt."""
        results = self.search(query, n_results)
        
        if not results:
            return "No relevant information found in the knowledge base."
        
        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(
                f"[Source: {result['source']}, Page {result['page'] + 1}]\n"
                f"{result['content']}"
            )
        
        return "\n\n---\n\n".join(context_parts)


# Singleton instance
_kb_instance = None

def get_knowledge_base() -> KnowledgeBase:
    """Get the singleton KnowledgeBase instance."""
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase()
    return _kb_instance


if __name__ == "__main__":
    print("=" * 60)
    print("ESAAL Knowledge Base - Ingestion Test")
    print("=" * 60)
    
    kb = get_knowledge_base()
    result = kb.ingest_pdf(force=True)  # Force re-ingest
    print(f"\nIngestion result: {result}")
    
    print("\n" + "=" * 60)
    print("Testing Search...")
    print("=" * 60)
    
    test_queries = [
        "What services does Esaal offer?",
        "How can I book a consultation?",
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        results = kb.search(query, n_results=2)
        for i, result in enumerate(results, 1):
            print(f"\n   Result {i} (distance: {result['distance']:.4f}):")
            print(f"   Page {result['page'] + 1}: {result['content'][:150]}...")
