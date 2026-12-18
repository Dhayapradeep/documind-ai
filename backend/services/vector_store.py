
import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path
from uuid import uuid4

# Persistent database directory
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "chroma_db"

# Initialize ChromaDB
client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# Create or access a collection
collection = client.get_or_create_collection(
    name="documind_documents",
    metadata={"hnsw:space": "cosine"}
)

# Load embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def store_document(chunks, filename):
    """
    Generate embeddings and store document chunks.
    """

    if not chunks:
        raise ValueError("No chunks available to store.")

    texts = [chunk["text"] for chunk in chunks]

    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True
    )

    document_id = str(uuid4())

    ids = [
        str(uuid4())
        for _ in chunks
    ]

    metadatas = [
        {
            "document_id": document_id,
            "filename": filename,
            "page_number": chunk["page_number"],
            "chunk_id": chunk["chunk_id"]
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    return {
        "document_id": document_id,
        "stored_chunks": len(chunks)
    }


def search_documents(question, document_id=None, document_ids=None, top_k=3):
    """
    Find relevant document chunks using semantic search.
    Supports one document, multiple documents, or all documents.
    """

    query_embedding = embedding_model.encode(
        question,
        normalize_embeddings=True
    )

    total_documents = collection.count()

    if total_documents == 0:
        return []

    query_arguments = {
        "query_embeddings": [query_embedding.tolist()],
        "n_results": min(top_k, total_documents)
    }

    # Search across selected documents
    if document_ids:
        query_arguments["where"] = {
            "document_id": {
                "$in": document_ids
            }
        }

    # Search within one document
    elif document_id:
        query_arguments["where"] = {
            "document_id": document_id
        }

    # If neither ID is provided, search all documents
    results = collection.query(**query_arguments)

    matches = []

    if results["documents"] and results["documents"][0]:
        for i, text in enumerate(results["documents"][0]):
            matches.append({
                "text": text,
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })

    return matches
