from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

# 1. Environment variables load karein
load_dotenv()

# 2. FastAPI instance
app = FastAPI()

# 3. CORS Middleware (Frontend communication ke liye - Open for all)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Groq Client initialize karein
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    api_key = "temporary_key_for_build"

client = Groq(api_key=api_key)

# Pydantic model for input
class ChatRequest(BaseModel):
    message: str

@app.get("/")
def read_root():
    return {"message": "AI Personal Assistant API is running on Vercel! ⚡"}

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Real key check karein run time par
        real_api_key = os.getenv("GROQ_API_KEY")
        if not real_api_key:
            raise HTTPException(status_code=500, detail="GROQ_API_KEY is not configured in Vercel Settings.")
        
        # Fresh client with actual key
        run_client = Groq(api_key=real_api_key)
        
        chat_completion = run_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful, friendly, and intelligent AI personal assistant."},
                {"role": "user", "content": request.message}
            ],
            model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b"),
        )
        
        reply = chat_completion.choices[0].message.content
        return {"reply": reply}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
