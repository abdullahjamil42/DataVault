"""Chat API endpoints."""

import uuid

from fastapi import APIRouter
from langchain_groq import ChatGroq

from src.api.models import ChatRequest, ChatResponse
from src.db.vector_store import VectorStore
from src.utils import get_config, get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with the dataset assistant using RAG."""
    config = get_config()
    vector_store = VectorStore()
    
    # Get relevant context from vector store
    context = vector_store.retrieve_context(
        query=request.message,
        n_results=5,
    )
    
    # Create LLM
    llm = ChatGroq(
        model=config.llm.model,
        temperature=config.llm.temperature,
        groq_api_key=config.llm.api_keys.groq,
    )
    
    # Build prompt with context
    context_text = "\n\n".join([
        f"[Source: {c['source']}] {c['content']}"
        for c in context
    ])
    
    prompt = f"""You are a helpful research dataset assistant. Answer the user's question based on the following context about datasets.

Context:
{context_text}

User Question: {request.message}

Please provide a clear, concise answer with specific dataset recommendations when relevant. If you mention specific datasets, cite the source.

Answer:"""
    
    # Generate response
    response = llm.predict(prompt)
    
    # Format sources
    sources = []
    if request.include_sources:
        sources = [
            {
                "title": c.get("title", ""),
                "source": c.get("source", ""),
                "relevance_score": c.get("relevance_score", 0),
            }
            for c in context
        ]
    
    conversation_id = request.conversation_id or str(uuid.uuid4())
    
    logger.info("Chat response generated", conversation_id=conversation_id)
    
    return ChatResponse(
        response=response,
        sources=sources,
        conversation_id=uuid.UUID(conversation_id),
    )
