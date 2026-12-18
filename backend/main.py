from pydantic import BaseModel, Field
from services.llm_service import generate_answer
from services.vector_store import (
    store_document,
    search_documents
)
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from database import (
    create_conversation,
    save_message,
    get_conversations,
    get_messages,
    delete_conversation
)
from services.pdf_processor import (
    extract_text_from_pdf,
    create_chunks
)

app = FastAPI(
    title="DocuMind AI",
    description="AI-powered document intelligence assistant",
    version="1.0.0"
)


# Allow our Next.js frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.get("/")
def home():
    return {
        "message": "Welcome to DocuMind AI!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }



@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 10 MB."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    try:
        extracted_pages = extract_text_from_pdf(content)

        if not extracted_pages:
            raise HTTPException(
                status_code=422,
                detail="No readable text found."
            )

        chunks = create_chunks(extracted_pages)

        # Generate embeddings and store in ChromaDB
        storage_result = store_document(
            chunks,
            file.filename
        )

        return {
            "success": True,
            "filename": file.filename,
            "document_id": storage_result["document_id"],
            "total_pages": len(extracted_pages),
            "total_characters": sum(
                len(page["text"]) for page in extracted_pages
            ),
            "total_chunks": storage_result["stored_chunks"],
            "message": "PDF processed and stored successfully!"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(error)}"
        )

    finally:
        await file.close()


class SearchRequest(BaseModel):
    question: str
    document_id: str | None = None
    top_k: int = Field(default=3, ge=1, le=10)



class ChatRequest(BaseModel):
    question: str
    document_id: str | None = None
    document_ids: list[str] | None = None
    top_k: int = Field(default=3, ge=1, le=10)




@app.post("/search")
def search_document(request: SearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        results = search_documents(
            question=request.question,
            document_id=request.document_id,
            top_k=request.top_k
        )

        return {
            "success": True,
            "question": request.question,
            "total_results": len(results),
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(error)}"
        )


@app.post("/chat")
def chat_with_document(request: ChatRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )


    try:
        # Step 1: Retrieve relevant document chunks
        retrieved_chunks = search_documents(
            question=request.question,
            document_id=request.document_id,
            document_ids=request.document_ids,
            top_k=request.top_k
        )

        # Step 2: Generate AI answer using Qwen
        result = generate_answer(
            question=request.question,
            context_chunks=retrieved_chunks
        )

        # Step 3: Return the answer and sources
        return {
            "success": True,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"],
            "total_sources": len(result["sources"])
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(error)}"
        )


class ConversationRequest(BaseModel):
    title: str = "New Conversation"


class MessageRequest(BaseModel):
    conversation_id: str
    role: str
    content: str


@app.post("/conversations")
def create_new_conversation(request: ConversationRequest):
    conversation_id = create_conversation(request.title)

    return {
        "success": True,
        "conversation_id": conversation_id,
        "message": "Conversation created successfully."
    }


@app.get("/conversations")
def list_conversations():
    return get_conversations()


@app.get("/conversations/{conversation_id}/messages")
def list_messages(conversation_id: str):
    return get_messages(conversation_id)


@app.post("/conversations/messages")
def add_message(request: MessageRequest):
    save_message(
        request.conversation_id,
        request.role,
        request.content
    )

    return {
        "success": True,
        "message": "Message saved successfully."
    }


@app.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: str):
    deleted = delete_conversation(conversation_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "message": "Conversation deleted successfully."
    }
