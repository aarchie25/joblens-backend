from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client
from dotenv import load_dotenv
from pydantic import BaseModel
from ai.jd_analyzer import analyze_job_description
from ai.resume_scorer import extract_text_from_pdf, score_resume
from ai.cover_letter import generate_cover_letter
import os
import tempfile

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

class CoverLetterRequest(BaseModel):
    job_id: str
    company: str
    role: str
    job_description: str
    resume_text: str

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
        analysis = analyze_job_description(req.job_description)
        supabase.table("jobs").update({
            "ai_analysis": analysis
        }).eq("id", req.job_id).execute()
        return {"success": True, "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/score-resume")
async def score_resume_endpoint(
    job_id: str = Form(...),
    job_description: str = Form(...),
    resume: UploadFile = File(...)
):
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(await resume.read())
            tmp_path = tmp.name

        resume_text = extract_text_from_pdf(tmp_path)

        if not resume_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from PDF."
            )

        result = score_resume(resume_text, job_description)

        supabase.table("jobs").update({
            "resume_score": result["score"],
            "ai_analysis": result
        }).eq("id", job_id).execute()

        os.unlink(tmp_path)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-cover-letter")
async def cover_letter_endpoint(req: CoverLetterRequest):
    try:
        letter = generate_cover_letter(
            resume_text=req.resume_text,
            job_description=req.job_description,
            company=req.company,
            role=req.role
        )
        return {"cover_letter": letter}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))