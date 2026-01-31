# PDF Smart Knowledge Chatbot (RAG)

A production-grade web application to chat with your PDF documents using Retrieval-Augmented Generation (RAG).

## Features

- **PDF Upload**: Upload multiple PDF documents.
- **RAG Engine**: Extracts text, chunks it, embeds it, and retrieves relevant context for answers.
- **Answer Quality**: Provides structured, cited answers based *only* on the documents.
- **Modern UI**: Glassmorphism design, dark mode, responsive layout.
- **Session Persistence**: Chat sessions are unique per browser (stored in `localStorage` and backend memory).

## Tech Stack

- **Frontend**: React (Vite), CSS Modules (Glassmorphism), Lucide Icons, Axios.
- **Backend**: FastAPI (Python), LangChain, FAISS (Vector Store), OpenAI GPT-4o-mini.

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 16+
- OpenAI API Key (configured in backend/.env)

### Installation

1. **Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Frontend**:
   ```bash
   cd frontend
   npm install
   ```

### Running the App

1. Start the Backend:
   ```bash
   cd backend
   python -m uvicorn main:app --reload
   ```

2. Start the Frontend (in a new terminal):
   ```bash
   cd frontend
   npm run dev
   ```

3. Open your browser at `http://localhost:5173`.

## Architecture

- **`backend/rag.py`**: Handles PDF parsing (PyPDF2), Chunking (RecursiveCharacterTextSplitter), Embedding (OpenAI), and Vector Search (FAISS).
- **`frontend/src/App.jsx`**: Main state management (Session ID, Chat History).
- **`frontend/src/index.css`**: Global design system (variables, glassmorphism utilities).

## License
MIT
