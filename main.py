from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
import httpx, os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
REALTIME_MODEL = "gpt-4o-realtime-preview-2024-12-17"

app = FastAPI()

@app.get("/session")
async def create_realtime_session():
    url = "https://api.openai.com/v1/realtime/sessions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "model": REALTIME_MODEL,
        "voice": "alloy",
        "modalities": ["audio", "text"],
        "instructions": "You are a friendly voice assistant. Keep replies short and helpful."
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, headers=headers, json=body)
        if resp.status_code >= 400:
            raise HTTPException(status_code=500, detail=f"OpenAI session creation failed: {resp.text}")
        return resp.json()

# Serve static frontend AFTER API routes
app.mount("/", StaticFiles(directory="static", html=True), name="static")