from pydantic import BaseModel, Field
from typing import List, Optional


class IndexRequest(BaseModel):
    """Request model for indexing documents"""
    folder_path: Optional[str] = Field(
        default=None,
        description="Optional custom folder path to index. Uses default data folder if not provided."
    )


class IndexResponse(BaseModel):
    """Response model for indexing operation"""
    success: bool
    documents_indexed: int
    message: str


class Source(BaseModel):
    """Model for a source document reference"""
    id: str
    preview: str
    score: Optional[float] = None


class QueryRequest(BaseModel):
    """Request model for querying the knowledge base"""
    question: str = Field(
        ...,
        min_length=1,
        description="The question to ask the knowledge base"
    )


class QueryResponse(BaseModel):
    """Response model for query results"""
    answer: str
    sources: List[Source]
    relevance_warning: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response model"""
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    index_ready: bool
    documents_count: Optional[int] = None
