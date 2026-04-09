from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client
from dotenv import load_dotenv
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


@app.get("/")
def root():
    return {"message": "JobLens API is running! 🚀"}


@app.get("/test-db")
def test_db():
    result = supabase.table("jobs").select("count").execute()
    return {"database": "connected ✅", "result": result.data}
