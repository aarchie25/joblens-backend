from groq import Groq
from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pdfplumber
import json
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def score_resume(resume_text: str, job_description: str) -> dict:
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf = vectorizer.fit_transform([resume_text, job_description])
    similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    base_score = round(similarity * 100, 1)

    prompt = (
        "Compare this resume against the job description.\n"
        "Return ONLY a JSON object with these exact fields:\n"
        "{\n"
        '  "score": ' + str(base_score) + ',\n'
        '  "matching_skills": ["skill1", "skill2"],\n'
        '  "missing_skills": ["skill1", "skill2"],\n'
        '  "suggestions": ["Add X to your resume", "Highlight Y more"],\n'
        '  "verdict": "Strong match"\n'
        "}\n\n"
        "Rules:\n"
        "- verdict must be one of: Strong match, Decent match, Weak match\n"
        "- suggestions should be specific and actionable\n"
        "- return ONLY the JSON, no extra text, no markdown\n\n"
        "RESUME:\n"
        + resume_text[:3000]
        + "\n\nJOB DESCRIPTION:\n"
        + job_description[:2000]
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    raw = response.choices[0].message.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    return json.loads(raw)