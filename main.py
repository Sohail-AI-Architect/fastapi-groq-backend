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
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message}
            ],
            model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b"),
        )
        
        reply = chat_completion.choices[0].message.content
        return {"reply": reply}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
