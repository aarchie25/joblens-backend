from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client
from dotenv import load_dotenv
from pydantic import BaseModel
from ai.jd_analyzer import analyze_job_description
import os

load_dotenv()

app = FastAPI(title="JobLens API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

# ─── Models ───────────────────────────────────────
class AnalyzeRequest(BaseModel):
    job_id: str
    job_description: str

# ─── Routes ───────────────────────────────────────
@app.get("/")
def root():
    return {"message": "JobLens API is running! 🚀"}

@app.get("/test-db")
def test_db():
    result = supabase.table("jobs").select("count").execute()
    return {"database": "connected ✅", "result": result.data}

@app.post("/analyze-jd")
async def analyze_jd(req: AnalyzeRequest):
    try:
        # Call AI
        analysis = analyze_job_description(req.job_description)

        # Save back to database
        supabase.table("jobs").update({
            "ai_analysis": analysis
        }).eq("id", req.job_id).execute()

        return {"success": True, "analysis": analysis}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
