from groq import Groq
from dotenv import load_dotenv
import json
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def analyze_job_description(jd_text: str) -> dict:
    prompt = f"""
    Analyze this job description and return ONLY a JSON object with these exact fields:
    {{
      "required_skills": ["skill1", "skill2"],
      "nice_to_have_skills": ["skill1", "skill2"],
      "experience_years": 2,
      "salary_range": "$80k - $100k",
      "company_culture": "fast-paced startup",
      "red_flags": ["unrealistic expectations"],
      "green_flags": ["clear growth path"],
      "role_summary": "2 sentence summary of the role",
      "difficulty_level": "junior"
    }}

    Rules:
    - experience_years should be a number
    - difficulty_level must be one of: junior, mid, senior
    - if salary not mentioned put null
    - return ONLY the JSON, no extra text, no markdown

    Job Description:
    {jd_text}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    raw = response.choices[0].message.content.strip()

    # Clean up in case AI adds markdown
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    return json.loads(raw)