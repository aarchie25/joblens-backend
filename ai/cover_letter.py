from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_cover_letter(
    resume_text: str,
    job_description: str,
    company: str,
    role: str
) -> str:

    prompt = (
        "Write a compelling, personalized cover letter for this candidate.\n\n"
        "Rules:\n"
        "- Exactly 3 short paragraphs\n"
        "- Sound human and confident, not robotic\n"
        "- Match specific skills from the job description to resume experience\n"
        "- First paragraph: who you are and why this role excites you\n"
        "- Second paragraph: your most relevant experience and skills\n"
        "- Third paragraph: confident call to action\n"
        "- Do NOT use generic phrases like 'I am writing to express my interest'\n"
        "- Do NOT use 'I am passionate about' or 'I am excited to'\n\n"
        f"CANDIDATE RESUME:\n{resume_text[:2000]}\n\n"
        f"JOB: {role} at {company}\n\n"
        f"JOB DESCRIPTION:\n{job_description[:1500]}"
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    return response.choices[0].message.content