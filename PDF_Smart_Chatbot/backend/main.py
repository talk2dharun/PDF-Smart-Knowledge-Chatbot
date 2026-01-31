from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import shutil
import os
import uuid
from rag import rag_service

from fastapi.responses import JSONResponse
from fastapi import Request

app = FastAPI(title="PDF RAG Chatbot API")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    error_trace = traceback.format_exc()
    print(f"UNHANDLED EXCEPTION:\n{error_trace}")
    
    error_msg = str(exc)
    if "insufficient_quota" in error_msg or "429" in error_msg:
        return JSONResponse(
            status_code=429,
            content={"detail": "OpenAI API Quota Exceeded. Please check your billing."}
        )
    
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal Server Error: {str(exc)}"}
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    import os
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("CRITICAL: OPENROUTER_API_KEY is not set!")
    else:
        if not api_key.startswith("sk-or"):
             print(f"WARNING: OPENROUTER_API_KEY might be invalid (starts with {api_key[:5]}...)")
        else:
             print(f"INFO: OPENROUTER_API_KEY loaded successfully (starts with {api_key[:10]}...)")
    
    os.makedirs("uploads", exist_ok=True)
    print(f"INFO: Upload directory is {os.path.abspath('uploads')}")

class ChatRequest(BaseModel):
    message: str
    session_id: str

@app.post("/upload-pdf")
async def upload_pdf(
    file: UploadFile = File(...), 
    session_id: str = Form(...)
):
    print(f"DEBUG: Received upload request for {file.filename}, session: {session_id}")
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Sanitize filename
    safe_filename = "".join(c for c in file.filename if c.isalnum() or c in (' ', '.', '_', '-')).strip()
    file_path = os.path.join(upload_dir, f"{uuid.uuid4()}_{safe_filename}")
    
    print(f"DEBUG: Saving to {file_path}")
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"DEBUG: File saved. Starting processing...")
        result = await rag_service.process_pdf(file_path, session_id, safe_filename)
        print(f"DEBUG: Processing result: {result}")
        
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)
        
        if result["status"] == "error":
            # Pass the status code through if possible
            status_code = 500
            if "429" in result["message"]: status_code = 429
            raise HTTPException(status_code=status_code, detail=result["message"])
            
        return result
        
    except HTTPException as he:
        raise he
    except Exception as e:
        import traceback
        print(f"DEBUG: Error in upload_pdf endpoint:\n{traceback.format_exc()}")
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    return await rag_service.chat(request.message, request.session_id)

class ResetRequest(BaseModel):
    session_id: str

@app.post("/reset-session")
async def reset_session(request: ResetRequest):
    return rag_service.reset_session(request.session_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
