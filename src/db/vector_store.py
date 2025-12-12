"""ChromaDB vector store operations."""

from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from src.utils.config import get_config
from src.utils.logging import get_logger

logger = get_logger(__name__)


class VectorStore:
    """Vector store operations using ChromaDB."""
    
    def __init__(self):
        self.config = get_config()
        self.client: Optional[chromadb.Client] = None
        self.embeddings: Optional[SentenceTransformer] = None
        self._initialize()
    
    def _initialize(self) -> None:
        """Initialize ChromaDB client and embeddings."""
        try:
            # Initialize ChromaDB client
            chroma_host = self.config.vector_store.host
            chroma_port = self.config.vector_store.port
            
            # Try to connect to ChromaDB with retry logic
            try:
                self.client = chromadb.HttpClient(
                    host=chroma_host,
                    port=chroma_port,
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True,
                    )
                )
                # Test connection
                self.client.heartbeat()
            except Exception as conn_err:
                logger.warning(
                    "ChromaDB connection failed, will retry on first use",
                    error=str(conn_err),
                    host=chroma_host,
                    port=chroma_port,
                )
                # Set client to None to allow retry later
                self.client = None
            
            # Initialize SentenceTransformer embeddings (local, free)
            self.embeddings = SentenceTransformer(self.config.embedding.model)
            
            logger.info(
                "Vector store initialized",
                host=chroma_host,
                port=chroma_port,
                embedding_model=self.config.embedding.model,
            )
        except Exception as e:
            logger.error("Failed to initialize vector store", error=str(e))
            raise
    
    def get_collection(self, name: str) -> chromadb.Collection:
        """Get or create a ChromaDB collection."""
        try:
            collection = self.client.get_or_create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"},
            )
            return collection
        except Exception as e:
            logger.error("Failed to get collection", collection=name, error=str(e))
            raise
    
    def add_datasets(
        self,
        datasets: List[Dict[str, Any]],
        collection_name: Optional[str] = None,
    ) -> None:
        """Add datasets to vector store."""
        if collection_name is None:
            collection_name = self.config.vector_store.collections.datasets
        
        collection = self.get_collection(collection_name)
        
        # Prepare documents and metadata
        documents = []
        metadatas = []
        ids = []
        
        for dataset in datasets:
            # Create searchable text
            text = f"{dataset['name']}\n{dataset.get('description', '')}"
            if dataset.get('tags'):
                text += f"\nTags: {', '.join(dataset['tags'])}"
            
            documents.append(text)
            metadatas.append({
                "dataset_id": str(dataset["id"]),
                "name": dataset["name"],
                "source": dataset["source"],
                "domain": dataset.get("domain", ""),
                "trend_score": dataset.get("trend_score", 0.0),
                "quality_score": dataset.get("quality_score", 0.0),
            })
            ids.append(str(dataset["id"]))
        
        # Generate embeddings in batches
        batch_size = self.config.embedding.batch_size
        for i in range(0, len(documents), batch_size):
            batch_docs = documents[i:i + batch_size]
            batch_meta = metadatas[i:i + batch_size]
            batch_ids = ids[i:i + batch_size]
            
            # Generate embeddings using SentenceTransformer
            embeddings = self.embeddings.encode(batch_docs, convert_to_numpy=True).tolist()
            
            # Add to collection
            collection.add(
                documents=batch_docs,
                embeddings=embeddings,
                metadatas=batch_meta,
                ids=batch_ids,
            )
        
        logger.info(
            "Datasets added to vector store",
            count=len(datasets),
            collection=collection_name,
        )
    
    def search_similar_datasets(
        self,
        query: str,
        n_results: int = 10,
        filter_dict: Optional[Dict[str, Any]] = None,
        collection_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search for similar datasets using semantic search."""
        if collection_name is None:
            collection_name = self.config.vector_store.collections.datasets
        
        collection = self.get_collection(collection_name)
        
        # Generate query embedding using SentenceTransformer
        query_embedding = self.embeddings.encode([query], convert_to_numpy=True).tolist()[0]
        
        # Search
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_dict,
            include=["documents", "metadatas", "distances"],
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results["ids"][0])):
            formatted_results.append({
                "dataset_id": results["metadatas"][0][i]["dataset_id"],
                "name": results["metadatas"][0][i]["name"],
                "source": results["metadatas"][0][i]["source"],
                "domain": results["metadatas"][0][i]["domain"],
                "trend_score": results["metadatas"][0][i]["trend_score"],
                "quality_score": results["metadatas"][0][i]["quality_score"],
                "similarity_score": 1 - results["distances"][0][i],  # Convert distance to similarity
                "text": results["documents"][0][i],
            })
        
        logger.info(
            "Semantic search completed",
            query=query,
            results_count=len(formatted_results),
        )
        
        return formatted_results
    
    def find_similar_to_dataset(
        self,
        dataset_id: str,
        n_results: int = 5,
        collection_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Find datasets similar to a given dataset."""
        if collection_name is None:
            collection_name = self.config.vector_store.collections.datasets
        
        collection = self.get_collection(collection_name)
        
        # Get the dataset's embedding
        result = collection.get(
            ids=[dataset_id],
            include=["embeddings", "documents"],
        )
        
        if not result["ids"]:
            logger.warning("Dataset not found in vector store", dataset_id=dataset_id)
            return []
        
        # Search for similar datasets
        embedding = result["embeddings"][0]
        results = collection.query(
            query_embeddings=[embedding],
            n_results=n_results + 1,  # +1 because the dataset itself will be included
            include=["documents", "metadatas", "distances"],
        )
        
        # Format results (exclude the dataset itself)
        formatted_results = []
        for i in range(len(results["ids"][0])):
            if results["ids"][0][i] != dataset_id:
                formatted_results.append({
                    "dataset_id": results["metadatas"][0][i]["dataset_id"],
                    "name": results["metadatas"][0][i]["name"],
                    "source": results["metadatas"][0][i]["source"],
                    "domain": results["metadatas"][0][i]["domain"],
                    "similarity_score": 1 - results["distances"][0][i],
                })
        
        return formatted_results[:n_results]
    
    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        collection_name: Optional[str] = None,
    ) -> None:
        """Add general documents to vector store for RAG."""
        if collection_name is None:
            collection_name = self.config.vector_store.collections.documents
        
        collection = self.get_collection(collection_name)
        
        docs = []
        metadatas = []
        ids = []
        
        for i, doc in enumerate(documents):
            docs.append(doc["content"])
            metadatas.append({
                "source": doc.get("source", ""),
                "title": doc.get("title", ""),
                "type": doc.get("type", "document"),
            })
            ids.append(doc.get("id", f"doc_{i}"))
        
        # Generate embeddings in batches
        batch_size = self.config.embedding.batch_size
        for i in range(0, len(docs), batch_size):
            batch_docs = docs[i:i + batch_size]
            batch_meta = metadatas[i:i + batch_size]
            batch_ids = ids[i:i + batch_size]
            
            embeddings = self.embeddings.encode(batch_docs, convert_to_numpy=True).tolist()
            
            collection.add(
                documents=batch_docs,
                embeddings=embeddings,
                metadatas=batch_meta,
                ids=batch_ids,
            )
        
        logger.info(
            "Documents added to vector store",
            count=len(documents),
            collection=collection_name,
        )
    
    def retrieve_context(
        self,
        query: str,
        n_results: int = 5,
        collection_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context for RAG queries."""
        if collection_name is None:
            collection_name = self.config.vector_store.collections.documents
        
        collection = self.get_collection(collection_name)
        
        # Generate query embedding using SentenceTransformer
        query_embedding = self.embeddings.encode([query], convert_to_numpy=True).tolist()[0]
        
        # Search
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )
        
        # Format context
        context = []
        for i in range(len(results["ids"][0])):
            context.append({
                "content": results["documents"][0][i],
                "source": results["metadatas"][0][i].get("source", ""),
                "title": results["metadatas"][0][i].get("title", ""),
                "relevance_score": 1 - results["distances"][0][i],
            })
        
        return context
    
    def delete_dataset(self, dataset_id: str, collection_name: Optional[str] = None) -> None:
        """Delete a dataset from vector store."""
        if collection_name is None:
            collection_name = self.config.vector_store.collections.datasets
        
        collection = self.get_collection(collection_name)
        collection.delete(ids=[dataset_id])
        
        logger.info("Dataset deleted from vector store", dataset_id=dataset_id)
    
    def clear_collection(self, collection_name: str) -> None:
        """Clear all data from a collection."""
        try:
            self.client.delete_collection(name=collection_name)
            logger.warning("Collection cleared", collection=collection_name)
        except Exception as e:
            logger.error("Failed to clear collection", collection=collection_name, error=str(e))
