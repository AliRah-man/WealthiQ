# WealthIQ RAG System

A production-ready **Retrieval-Augmented Generation (RAG)** system that provides AI-powered answers grounded in a custom knowledge base.

![WealthIQ RAG](https://img.shields.io/badge/WealthIQ-RAG%20System-blue?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=for-the-badge&logo=openai&logoColor=white)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              USER                                        │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   Next.js Frontend      │
                    │   (Tailwind CSS UI)     │
                    │   localhost:3000        │
                    └────────────┬────────────┘
                                 │ HTTP (Proxy)
         ┌───────────────────────┴───────────────────────┐
         │                                               │
         ▼                                               ▼
┌─────────────────┐                           ┌─────────────────┐
│ POST /api/index │                           │ POST /api/query │
│ (Indexing)      │                           │ (RAG Pipeline)  │
└────────┬────────┘                           └────────┬────────┘
         │                                             │
         ▼                                             ▼
┌─────────────────┐                           ┌─────────────────┐
│ LangChain       │                           │ 1. Embed Query  │
│ • DirectoryLoader                           │ 2. Similarity   │
│ • TextSplitter  │                           │    Search (K=5) │
│ • Embeddings    │                           │ 3. LLM Generate │
└────────┬────────┘                           └────────┬────────┘
         │                                             │
         └────────────────┬────────────────────────────┘
                          ▼
                 ┌─────────────────┐
                 │   ChromaDB      │
                 │   (./chroma_db) │
                 │   Vector Store  │
                 └─────────────────┘
```

---

## ✨ Features

- **🔍 Intelligent Retrieval**: Semantic search using OpenAI embeddings
- **🤖 Grounded Responses**: GPT-4o-mini answers based only on knowledge base
- **📄 Source Attribution**: Every answer includes source documents
- **⚡ Real-time Indexing**: One-click document indexing
- **🎨 Modern UI**: Glassmorphism design with dark theme
- **🛡️ Edge Case Handling**: Empty queries, low relevance, index not ready

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python) |
| Orchestration | LangChain |
| Vector Database | ChromaDB (file-based) |
| LLM & Embeddings | OpenAI (GPT-4o-mini, text-embedding-3-small) |
| Frontend | Next.js 14 + Tailwind CSS |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- OpenAI API Key

### 1. Clone & Setup Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd WealthIQ-task

# Create .env file with your OpenAI API key
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the backend server
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
# Open new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API Docs**: http://localhost:8000/docs

---

## 📖 Usage

### 1. Index Documents

Click the **"Index Documents"** button in the header to index the sample documents from `backend/data/`.

### 2. Ask Questions

Type your question in the input field and press Enter or click Send.

### 3. View Sources

Each answer includes source cards showing where the information came from.

---

## 📡 API Endpoints

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "index_ready": true,
  "documents_count": 15
}
```

### Index Documents
```http
POST /api/index
```

**Response:**
```json
{
  "success": true,
  "documents_indexed": 15,
  "message": "Successfully indexed 15 chunks from 5 documents"
}
```

### Query Knowledge Base
```http
POST /api/query
Content-Type: application/json

{
  "question": "What are the pricing plans?"
}
```

**Response:**
```json
{
  "answer": "WealthIQ offers flexible pricing plans including...",
  "sources": [
    {
      "id": "pricing_chunk_0001",
      "preview": "WealthIQ offers flexible pricing to accommodate...",
      "score": 0.892
    }
  ]
}
```

---

## 🧪 Testing Grounded Responses

Try asking questions **not** in the knowledge base:

```
"What is the weather today?"
"Tell me about quantum computing"
```

The system should respond with:
> "Not enough information in the knowledge base to answer this question."

---

## 📁 Project Structure

```
WealthIQ-task/
├── .env                    # Environment variables
├── .env.example            # Environment template
├── README.md               # This file
│
├── backend/
│   ├── main.py             # FastAPI application
│   ├── config.py           # Configuration settings
│   ├── requirements.txt    # Python dependencies
│   ├── chroma_db/          # Vector store (auto-created)
│   ├── data/               # Sample documents
│   │   ├── wealthiq_overview.txt
│   │   ├── investment_strategies.txt
│   │   ├── pricing.txt
│   │   ├── faq.txt
│   │   └── getting_started.txt
│   ├── models/
│   │   └── schemas.py      # Pydantic models
│   └── services/
│       ├── indexing.py     # Indexing pipeline
│       └── rag.py          # RAG query pipeline
│
└── frontend/
    ├── package.json
    ├── next.config.js      # API proxy config
    ├── tailwind.config.js
    ├── app/
    │   ├── layout.tsx
    │   ├── page.tsx        # Main chat UI
    │   └── globals.css     # Styling
    └── ...
```

---

## 🔧 Configuration

Key settings in `backend/config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `CHUNK_SIZE` | 600 | Characters per text chunk |
| `CHUNK_OVERLAP` | 60 | Overlap between chunks |
| `TOP_K` | 5 | Number of documents to retrieve |
| `RELEVANCE_THRESHOLD` | 0.3 | Minimum relevance score |
| `LLM_MODEL` | gpt-4o-mini | OpenAI model for generation |
| `EMBEDDING_MODEL` | text-embedding-3-small | OpenAI embedding model |

---

## 🚢 Deployment

### Backend (Render)

1. Connect GitHub repository
2. Set environment variables in Render dashboard
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Frontend (Vercel)

1. Connect GitHub repository
2. Set API URL environment variable
3. Vercel auto-detects Next.js and deploys

---

## 📜 License

MIT License - feel free to use this project for learning and development.

---

## 🙏 Acknowledgments

- OpenAI for GPT-4o-mini and embeddings
- LangChain for the RAG orchestration framework
- ChromaDB for the vector database
- Vercel/Next.js for the frontend framework
"# WealthIQ-task" 
"# WealthiQ" 
