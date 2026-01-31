import os
from typing import List, Dict
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
# OpenRouter uses the OpenAI Client
from langchain_openai import ChatOpenAI
# Local Embeddings (Free, Fast, No Rate Limits)
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv

load_dotenv()

class RAGService:
    def __init__(self):
        # 1. Embeddings: Use Local CPU Embeddings (Robust, Free)
        print("Initializing Local Embeddings (all-MiniLM-L6-v2)...")
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # 2. LLM: Use OpenRouter
        api_key = os.getenv("OPENROUTER_API_KEY")
        self.llm = ChatOpenAI(
            model="google/gemini-2.0-flash-001", # Reliable, fast model on OpenRouter
            openai_api_key=api_key,
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=0,
            default_headers={
                "HTTP-Referer": "http://localhost:5173", # Required by OpenRouter
                "X-Title": "PDF Smart Chatbot"
            }
        )
        
        # Store vector stores in memory: session_id -> FAISS index
        self.vector_stores: Dict[str, FAISS] = {}
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, 
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )

        self.system_prompt = (
            "You are a helpful assistant designed to answer questions based on the uploaded PDFs.\n"
            "Answer the question based ONLY on the following context:\n"
            "{context}\n\n"
            "If the answer is not in the context, say exactly: 'I could not find this information in the uploaded documents.'\n"
            "Provide clear, structured answers. Use bullet points where appropriate.\n"
            "Cite page numbers if available (e.g. [Page 5])."
        )

    async def process_pdf(self, file_path: str, session_id: str, filename: str):
        """
        Reads a PDF, extracts text with page numbers, chunks it, and adds to FAISS.
        """
        try:
            reader = PdfReader(file_path)
            
            # Extract text with metadata
            docs = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    page_chunks = self.text_splitter.create_documents(
                        [text], 
                        metadatas=[{"page": i + 1, "source": filename}]
                    )
                    docs.extend(page_chunks)
            
            if not docs:
                return {"status": "error", "message": "No text extracted from PDF."}

            # Create or update vector store (No batching needed for local embeddings!)
            print(f"Adding {len(docs)} chunks to vector store for session {session_id}")
            if session_id in self.vector_stores:
                self.vector_stores[session_id].add_documents(docs)
            else:
                self.vector_stores[session_id] = FAISS.from_documents(docs, self.embeddings)
            
            return {
                "status": "success", 
                "message": f"Processed {len(docs)} chunks from {filename}.",
                "chunks": len(docs)
            }
            
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print("="*60)
            print("CRITICAL ERROR in process_pdf:")
            print(f"Exception Type: {type(e)}")
            print(f"Exception Message: {str(e)}")
            print("Traceback:")
            print(error_trace)
            print("="*60)
            
            error_msg = str(e)
            if "ResourceExhausted" in error_msg or "429" in error_msg:
                return {
                    "status": "error", 
                    "message": "Gemini API Quota Exceeded (429). Free tier typically allows 60 requests/min. Please wait a moment."
                }
            if "InvalidArgument" in error_msg or "400" in error_msg:
                 return {
                    "status": "error",
                    "message": "Gemini API Error: Invalid Argument (e.g. unsupported PDF text)."
                }
            
            return {"status": "error", "message": f"Processing failed: {error_msg}"}

    async def chat(self, message: str, session_id: str):
        if session_id not in self.vector_stores:
            return {
                "response": "Please upload a PDF first to start chatting.",
                "sources": []
            }
            
        try:
            vectorstore = self.vector_stores[session_id]
            # Retrieve top k chunks
            retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
            # Create chain
            prompt = ChatPromptTemplate.from_template(f"Answer this query: {{question}}\n\n{self.system_prompt}")
            def format_docs(docs):
                return "\n\n".join(f"[Page {d.metadata.get('page', '?')}] {d.page_content}" for d in docs)
            # Context retrieval
            retrieved_docs = retriever.invoke(message)
            formatted_context = format_docs(retrieved_docs)
            # Generate Answer
            chain = (
                ChatPromptTemplate.from_messages([
                    ("system", self.system_prompt),
                    ("user", "{question}")
                ])
                | self.llm
                | StrOutputParser()
            )
            response_text = chain.invoke({
                "context": formatted_context,
                "question": message
            })
            # Deduplicate sources
            sources = []
            seen = set()
            for d in retrieved_docs:
                source_str = f"{d.metadata.get('source')} (Page {d.metadata.get('page')})"
                if source_str not in seen:
                    sources.append(source_str)
                    seen.add(source_str)
            return {
                "response": response_text,
                "sources": sources
            }
        except Exception as e:
            import traceback
            print("="*60)
            print("ERROR IN CHAT:")
            print(traceback.format_exc())
            print("="*60)
            if "ResourceExhausted" in str(e) or "429" in str(e):
                return {
                    "response": "⚠️ Error: Gemini API Limit Reached. Please wait a minute.",
                    "sources": []
                }
            return {
                "response": "⚠️ An error occurred.",
                "sources": []
            }

    def reset_session(self, session_id: str):
        if session_id in self.vector_stores:
            del self.vector_stores[session_id]
        return {"status": "cleared"}

rag_service = RAGService()
