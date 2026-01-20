"""
Indexing Service - Handles document loading, chunking, and embedding
"""
import os
from pathlib import Path
from typing import Tuple

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

import config


def get_embeddings() -> OpenAIEmbeddings:
    """Initialize OpenAI embeddings model"""
    return OpenAIEmbeddings(
        model=config.EMBEDDING_MODEL,
        openai_api_key=config.OPENAI_API_KEY
    )


def load_documents(folder_path: Path = None):
    """
    Load documents from the specified folder
    
    Args:
        folder_path: Path to the folder containing documents. Defaults to config.DATA_FOLDER
        
    Returns:
        List of loaded documents
    """
    folder = folder_path or config.DATA_FOLDER
    
    if not folder.exists():
        raise FileNotFoundError(f"Data folder not found: {folder}")
    
    # Load text files
    loader = DirectoryLoader(
        str(folder),
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    
    documents = loader.load()
    
    if not documents:
        raise ValueError(f"No documents found in {folder}")
    
    return documents


def chunk_documents(documents) -> list:
    """
    Split documents into chunks for better retrieval
    
    Args:
        documents: List of loaded documents
        
    Returns:
        List of document chunks
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    
    # Add unique IDs to each chunk
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"chunk_{i:04d}"
        if "source" in chunk.metadata:
            # Clean up source path for display
            source_path = Path(chunk.metadata["source"])
            chunk.metadata["source_name"] = source_path.stem
    
    return chunks


def create_vector_store(chunks) -> Chroma:
    """
    Create and persist a ChromaDB vector store from document chunks
    
    Args:
        chunks: List of document chunks
        
    Returns:
        Chroma vector store instance
    """
    embeddings = get_embeddings()
    
    # Initialize ChromaDB client to avoid file locking issues
    import chromadb
    client = chromadb.PersistentClient(path=str(config.CHROMA_DB_PATH))
    
    try:
        # Try to get existing collection
        collection = client.get_collection(config.COLLECTION_NAME)
        # Delete existing data instead of the folder (fixes WinError 32)
        if collection.count() > 0:
            collection.delete(where={})
    except ValueError:
        # Collection doesn't exist, create it
        pass
    
    # Create vector store using the existing persistent client
    vector_store = Chroma(
        client=client,
        collection_name=config.COLLECTION_NAME,
        embedding_function=embeddings,
    )
    
    # Add documents
    vector_store.add_documents(documents=chunks)
    
    return vector_store


def index_documents(folder_path: Path = None) -> Tuple[bool, int, str]:
    """
    Full indexing pipeline: load, chunk, embed, and store documents
    
    Args:
        folder_path: Optional custom folder path
        
    Returns:
        Tuple of (success, document_count, message)
    """
    try:
        # Load documents
        documents = load_documents(folder_path)
        
        # Chunk documents
        chunks = chunk_documents(documents)
        
        # Create vector store
        vector_store = create_vector_store(chunks)
        
        return True, len(chunks), f"Successfully indexed {len(chunks)} chunks from {len(documents)} documents"
        
    except FileNotFoundError as e:
        return False, 0, str(e)
    except ValueError as e:
        return False, 0, str(e)
    except Exception as e:
        return False, 0, f"Indexing failed: {str(e)}"


def get_vector_store() -> Chroma:
    """
    Load existing ChromaDB vector store
    
    Returns:
        Chroma vector store instance or None if not exists
    """
    if not config.CHROMA_DB_PATH.exists():
        return None
    
    embeddings = get_embeddings()
    
    import chromadb
    client = chromadb.PersistentClient(path=str(config.CHROMA_DB_PATH))
    
    return Chroma(
        client=client,
        collection_name=config.COLLECTION_NAME,
        embedding_function=embeddings
    )


def is_index_ready() -> Tuple[bool, int]:
    """
    Check if the vector store is ready for queries
    
    Returns:
        Tuple of (is_ready, document_count)
    """
    try:
        vector_store = get_vector_store()
        if vector_store is None:
            return False, 0
        
        # Get collection count
        count = vector_store._collection.count()
        return count > 0, count
    except Exception:
        return False, 0
