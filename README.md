# DocuMind AI — Intelligent Document Assistant

An AI-powered document assistant that allows users to upload PDF documents, ask questions, and receive intelligent answers based on the content of their documents.

DocuMind AI uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant information from uploaded documents and generate context-aware responses using a locally running Large Language Model.

## Application Screenshots

### Dashboard
![DocuMind AI Dashboard](screenshots/dashboard.png)

### PDF Upload
![PDF Upload](screenshots/pdf-upload.png)

### AI Chat
![AI Chat](screenshots/ai-chat.png)


## Features

- **PDF Upload:** Upload and process multiple PDF documents.
- **AI-Powered Chat:** Ask questions and receive answers based on uploaded documents.
- **RAG Architecture:** Retrieve relevant document content before generating answers.
- **Semantic Search:** Find relevant information using vector embeddings.
- **Source References:** View the source filename and page number for answers.
- **Chat History:** Create, save, reopen, and delete conversations.
- **Local LLM:** Generate responses using Ollama without requiring a paid API.
- **Modern Dashboard:** Responsive interface built with Next.js and Tailwind CSS.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| LLM | Ollama — Qwen 2.5 1.5B |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| PDF Processing | PyPDF |
| Chat History Database | SQLite |

## How It Works

1. The user uploads one or more PDF documents.
2. The backend extracts text from the PDFs.
3. Extracted text is divided into smaller chunks.
4. Sentence Transformers converts the chunks into vector embeddings.
5. ChromaDB stores the embeddings and document metadata.
6. When the user asks a question, semantic search retrieves relevant chunks.
7. The retrieved context is sent to the local Qwen model through Ollama.
8. The AI generates an answer using the retrieved document content.
9. The response and its source references are displayed in the frontend.

## Project Structure

```text
documind-ai/
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── globals.css
│   │   └── layout.tsx
│   └── .env.local
│
├── backend/
│   ├── services/
│   │   ├── pdf_processor.py
│   │   ├── vector_store.py
│   │   └── llm_service.py
│   │
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── chroma_db/
│   └── chat_history.db
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd documind-ai
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
python -m uvicorn main:app --reload --port 8000
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Ollama Setup

Install Ollama from:

https://ollama.com/

Download the model:

```bash
ollama pull qwen2.5:1.5b
```

Run the model:

```bash
ollama run qwen2.5:1.5b
```

Keep Ollama running while using DocuMind AI.

### 4. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Open:

`http://localhost:3000`

## Requirements

- Python 3.11
- Node.js and npm
- Ollama
- Qwen 2.5 1.5B model
- Internet connection for initial dependency and model downloads

## Key Concepts Demonstrated

- Generative AI
- Retrieval-Augmented Generation (RAG)
- Large Language Models (LLMs)
- Vector Embeddings
- Semantic Search
- Vector Database
- REST API Development
- Full-Stack Development

## Future Improvements

- Support for additional document formats.
- Document associations with saved conversations.
- Improved source citation and document previews.
- User authentication and document-level access control.

## Author

**Dhayapradeep B.**

Generative AI | Python | Full-Stack Development
