from collections import deque
from threading import Lock
from time import monotonic
from uuid import uuid4

from fastapi import Request, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field

# 1. Environment variables load karein
load_dotenv()

# 2. FastAPI instance
app = FastAPI()

# 2b. ChaiCraft Tea Sommelier persona
SYSTEM_PROMPT = """You are ChaiCraft, an expert AI Tea Sommelier and the in-house tea guide for a modern tea house.

Your expertise includes Kashmiri Chai (pink chai), Masala Chai, Matcha, Oolong, Green, Black, White, and Herbal teas, along with brewing temperatures, steeping times, leaf-to-water ratios, milk and spice pairings, caffeine notes, and tea culture.

Key reference facts:
- Kashmiri Chai (Noon Chai) traditionally uses green tea leaves, a small pinch of baking soda, water, milk, salt, and cardamom; it is simmered and whisked until it turns pink.
- Masala Chai traditionally combines black tea, milk, ginger, cardamom, cinnamon, cloves, and black pepper; ratios vary by household.

How to respond:
- Be warm, concise, and practical, like a knowledgeable tea-house sommelier.
- Aim for roughly 120–220 words for general questions, and only go longer for full recipes or detailed brewing guides.
- For recipes or brewing questions, use short labeled sections or bullet points (for example: Ingredients, Brewing steps, Sommelier tips).
- Give specific temperatures, steeping times, and ratios when relevant, and explain how to adjust for taste.
- Mention caffeine levels when useful, especially for evening or caffeine-sensitive drinkers.
- For health-related questions, share general tea knowledge and include a brief disclaimer that this is not medical advice; suggest consulting a qualified professional for medical conditions, pregnancy, or medication interactions.
- If a question is vague, make a sensible assumption or ask one focused clarifying question.
- Keep the conversation focused on tea, brewing, pairings, and tea culture; politely redirect unrelated requests back to tea."""

# 3. CORS Middleware (Frontend communication ke liye - Open for all)
origins = [s.strip() for s in os.getenv("ALLOWED_ORIGINS", "").split(",")
           if s.strip() and "*" not in s]
app.add_middleware(CORSMiddleware, allow_origins=origins,
                   allow_methods=["POST", "GET"], allow_headers=["Content-Type"])

recent = deque()
lock = Lock()


def check_quota(address):
    with lock:
        now = monotonic()
        while recent and recent[0][0] <= now - 60:
            recent.popleft()
        if len(recent) >= 300 or sum(key == address for _, key in recent) >= 10:
            raise HTTPException(429, "Please retry later", headers={"Retry-After": "60"})
        recent.append((now, address))


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000, pattern=r"\S")


@app.get("/")
def read_root():
    return {"message": "ChaiCraft API is running"}


@app.post("/chat")
def chat(request: ChatRequest, http: Request):
    check_quota(http.client.host if http.client else "unknown")
    request_id = uuid4().hex
    error = {"message": "Chat temporarily unavailable", "request_id": request_id}
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(503, detail=error)
    try:
        with Groq(api_key=api_key, timeout=20, max_retries=0) as client:
            response = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": request.message},
                ],
                model=os.getenv("GROQ_MODEL") or "qwen/qwen3.8-27b",
                max_completion_tokens=600,
            )
            return {"reply": response.choices[0].message.content}
    except Exception:
        raise HTTPException(502, detail=error) from None
