import os
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from llama_cpp import Llama

TOKEN = os.environ.get("AI_ACCESS_TOKEN", "")
MODEL_PATH = Path(os.environ.get("MODEL_PATH", "models/qwen2.5-0.5b-instruct-q4_k_m.gguf"))
FRONTEND = Path(os.environ.get("FRONTEND_DIST", "frontend/dist"))
CTX = int(os.environ.get("MODEL_CTX", "2048"))
if not TOKEN:
    raise RuntimeError("AI_ACCESS_TOKEN is required")
if not MODEL_PATH.is_file():
    raise RuntimeError(f"Model file not found: {MODEL_PATH}")

app = FastAPI(title="Barq AI", version="2.0")
llm = None

@app.on_event("startup")
def load_model():
    global llm
    llm = Llama(model_path=str(MODEL_PATH), n_ctx=CTX, n_threads=max(1, (os.cpu_count() or 2)), verbose=False)

class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=30)
    max_tokens: int = Field(default=512, ge=1, le=1024)

def require_auth(authorization: str | None):
    expected = f"Bearer {TOKEN}"
    if not authorization or not __import__("hmac").compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="رمز الدخول غير صحيح أو انتهت الجلسة. افتح رابط المعاينة الكامل من GitHub Actions.")

@app.get("/health")
def health():
    return {"ok": True, "model_loaded": llm is not None, "model": MODEL_PATH.name}

@app.get("/api/status")
def status(authorization: str | None = Header(default=None)):
    require_auth(authorization)
    return {"ok": True, "model_loaded": llm is not None, "model": MODEL_PATH.name}

@app.post("/api/chat")
def chat(body: ChatRequest, authorization: str | None = Header(default=None)):
    require_auth(authorization)
    if llm is None:
        raise HTTPException(status_code=503, detail="النموذج ما زال يجهز")
    try:
        result = llm.create_chat_completion(
            messages=[m.model_dump() for m in body.messages],
            max_tokens=body.max_tokens,
            temperature=0.7,
            top_p=0.9,
        )
        return {"reply": result["choices"][0]["message"]["content"], "usage": result.get("usage", {})}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Model inference failed: {type(exc).__name__}")

if FRONTEND.is_dir():
    assets = FRONTEND / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")

    @app.get("/{full_path:path}")
    def frontend(full_path: str):
        candidate = (FRONTEND / full_path).resolve()
        if full_path and candidate.is_file() and FRONTEND.resolve() in candidate.parents:
            return FileResponse(candidate)
        index = FRONTEND / "index.html"
        if index.is_file():
            return FileResponse(index)
        return JSONResponse({"detail": "Frontend build missing"}, status_code=404)
