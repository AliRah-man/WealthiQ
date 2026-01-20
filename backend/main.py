"""
WealthIQ RAG System - FastAPI Backend
A production-ready Retrieval-Augmented Generation system
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from models.schemas import (
    IndexRequest, IndexResponse,
    QueryRequest, QueryResponse,
    ErrorResponse, HealthResponse
)
from services.indexing import index_documents, is_index_ready
from services.rag import query_knowledge_base
import config

# Initialize FastAPI app
app = FastAPI(
    title="WealthIQ RAG API",
    description="A production-ready Retrieval-Augmented Generation system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - Health check"""
    ready, count = is_index_ready()
    return HealthResponse(
        status="healthy",
        index_ready=ready,
        documents_count=count if ready else None
    )


@app.get("/health", response_model=HealthResponse)
@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    ready, count = is_index_ready()
    return HealthResponse(
        status="healthy",
        index_ready=ready,
        documents_count=count if ready else None
    )


@app.post(
    "/api/index",
    response_model=IndexResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def index_endpoint(request: IndexRequest = None):
    """
    Index documents from the data folder into ChromaDB.
    
    This endpoint triggers the indexing pipeline:
    1. Load documents from the data folder
    2. Chunk documents using RecursiveCharacterTextSplitter
    3. Generate embeddings using OpenAI text-embedding-3-small
    4. Store in ChromaDB for retrieval
    """
    try:
        folder_path = None
        if request and request.folder_path:
            folder_path = Path(request.folder_path)
            if not folder_path.exists():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Folder not found: {folder_path}"
                )
        
        success, count, message = index_documents(folder_path)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        
        return IndexResponse(
            success=True,
            documents_indexed=count,
            message=message
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Indexing failed: {str(e)}"
        )


@app.post(
    "/api/query",
    response_model=QueryResponse,
    responses={
        400: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def query_endpoint(request: QueryRequest):
    """
    Query the knowledge base using RAG.
    
    This endpoint performs:
    1. Embed the question using OpenAI
    2. Similarity search in ChromaDB (Top K=5)
    3. Filter by relevance threshold
    4. Generate grounded response using GPT-4o-mini
    5. Return answer with source references
    """
    # Validate question
    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty"
        )
    
    # Check if index is ready
    ready, _ = is_index_ready()
    if not ready:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge base not indexed. Please run POST /api/index first."
        )
    
    try:
        answer, sources, relevance_warning = query_knowledge_base(request.question.strip())
        
        return QueryResponse(
            answer=answer,
            sources=sources,
            relevance_warning=relevance_warning
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=config.PORT,
        reload=True
    )
