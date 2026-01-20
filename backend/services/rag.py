"""
RAG Service - Handles query processing and response generation
"""
from typing import List, Tuple, Optional

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import Document

import config
from services.indexing import get_vector_store
from models.schemas import Source


# Grounded system prompt to prevent hallucinations
SYSTEM_PROMPT = """You are a helpful assistant for the WealthIQ knowledge base. 
Answer the question ONLY using the provided context below. 

CRITICAL RULES:
1. If the answer is not found in the context, respond with: "Not enough information in the knowledge base to answer this question."
2. Do NOT use any outside knowledge or make assumptions.
3. Be concise and directly address the question.
4. If the context is partially relevant, use only the relevant parts and acknowledge any limitations.

Context:
{context}

Question: {question}

Answer:"""


def get_llm() -> ChatOpenAI:
    """Initialize the LLM for response generation"""
    return ChatOpenAI(
        model=config.LLM_MODEL,
        openai_api_key=config.OPENAI_API_KEY,
        temperature=0.1  # Low temperature for more factual responses
    )


def retrieve_documents(question: str) -> Tuple[List[Document], List[float]]:
    """
    Retrieve relevant documents from the vector store
    
    Args:
        question: The user's question
        
    Returns:
        Tuple of (documents, scores)
    """
    vector_store = get_vector_store()
    
    if vector_store is None:
        raise ValueError("Vector store not initialized. Please run indexing first.")
    
    # Retrieve with scores
    results = vector_store.similarity_search_with_relevance_scores(
        question,
        k=config.TOP_K
    )
    
    documents = [doc for doc, score in results]
    scores = [score for doc, score in results]
    
    return documents, scores


def filter_by_relevance(
    documents: List[Document], 
    scores: List[float]
) -> Tuple[List[Document], List[float], bool]:
    """
    Filter documents by relevance threshold
    
    Args:
        documents: Retrieved documents
        scores: Relevance scores
        
    Returns:
        Tuple of (filtered_docs, filtered_scores, is_low_relevance)
    """
    filtered_docs = []
    filtered_scores = []
    
    for doc, score in zip(documents, scores):
        if score >= config.RELEVANCE_THRESHOLD:
            filtered_docs.append(doc)
            filtered_scores.append(score)
    
    is_low_relevance = len(filtered_docs) == 0
    
    # If all documents are below threshold, still use top ones but flag it
    if is_low_relevance and documents:
        # Use top 2 documents anyway but warn
        filtered_docs = documents[:2]
        filtered_scores = scores[:2]
    
    return filtered_docs, filtered_scores, is_low_relevance


def format_context(documents: List[Document]) -> str:
    """Format retrieved documents into context string"""
    context_parts = []
    
    for i, doc in enumerate(documents):
        source_name = doc.metadata.get("source_name", f"Source {i+1}")
        context_parts.append(f"[{source_name}]:\n{doc.page_content}")
    
    return "\n\n---\n\n".join(context_parts)


def format_sources(documents: List[Document], scores: List[float]) -> List[Source]:
    """Format documents into Source response objects"""
    sources = []
    
    for doc, score in zip(documents, scores):
        chunk_id = doc.metadata.get("chunk_id", "unknown")
        source_name = doc.metadata.get("source_name", "document")
        
        # Create preview (first 150 chars)
        preview = doc.page_content[:150].strip()
        if len(doc.page_content) > 150:
            preview += "..."
        
        sources.append(Source(
            id=f"{source_name}_{chunk_id}",
            preview=preview,
            score=round(score, 3)
        ))
    
    return sources


def generate_response(question: str, context: str) -> str:
    """
    Generate response using the LLM with grounded prompt
    
    Args:
        question: User's question
        context: Retrieved context
        
    Returns:
        Generated answer
    """
    llm = get_llm()
    
    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)
    
    chain = prompt | llm
    
    response = chain.invoke({
        "context": context,
        "question": question
    })
    
    return response.content


def query_knowledge_base(question: str) -> Tuple[str, List[Source], Optional[str]]:
    """
    Full RAG pipeline: retrieve, filter, generate
    
    Args:
        question: User's question
        
    Returns:
        Tuple of (answer, sources, relevance_warning)
    """
    # Retrieve documents
    documents, scores = retrieve_documents(question)
    
    if not documents:
        return (
            "Not enough information in the knowledge base to answer this question.",
            [],
            "No relevant documents found"
        )
    
    # Filter by relevance
    filtered_docs, filtered_scores, is_low_relevance = filter_by_relevance(documents, scores)
    
    # Format context
    context = format_context(filtered_docs)
    
    # Generate response
    answer = generate_response(question, context)
    
    # Format sources
    sources = format_sources(filtered_docs, filtered_scores)
    
    # Add warning if low relevance
    relevance_warning = None
    if is_low_relevance:
        relevance_warning = "The retrieved documents have low relevance to your question. The answer may not be accurate."
    
    return answer, sources, relevance_warning
