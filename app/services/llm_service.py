import os
import json
from dotenv import load_dotenv

load_dotenv()

from groq import Groq


class LLMService:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing from .env")

        if not self.model:
            raise ValueError("GROQ_MODEL is missing from .env")

        self.client = Groq(api_key=api_key)

    def analyze_resumes(
        self,
        job_description: str,
        retrieved_resumes: list[dict]
    ) -> dict:

        if not retrieved_resumes:
            raise ValueError("No resumes provided for analysis.")

        # Prepare evidence for the LLM
        resume_context = []

        for resume in retrieved_resumes:
            resume_context.append({
                "resume_id": resume["resume_id"],
                "resume_type": resume["resume_type"],
                "chunks": [
                    {
                        "chunk_index": chunk["chunk_index"],
                        "content": chunk["content"],
                        "similarity_score": chunk["similarity_score"]
                    }
                    for chunk in resume["chunks"]
                ]
            })

        
        system_prompt = """
You are an expert technical recruiter and resume evaluator.

Your tasks:
1. Evaluate every supplied resume against the job description.
2. Assign each resume a match score out of 10.
3. Select the resume with the highest match score.
4. Generate a personalized cold email using the selected resume.

SCORING CRITERIA:

Evaluate each resume using this weighted rubric:

1. Job role alignment: 0-2 points
2. Required technical and professional skills: 0-3 points
3. Relevant work experience: 0-2 points
4. Projects and responsibilities: 0-2 points
5. Education and qualifications: 0-1 point

TOTAL: 10 POINTS

SCORING RULES:

- A resume targeting an unrelated job role must receive a low score.
- Consider the actual responsibilities of the job, not just matching keywords.
- Required skills are more important than preferred skills.
- Do not award points for skills that are not supported by resume evidence.
- Do not confuse mentioning a technology with practical experience using it.
- Do not assume missing information means the candidate lacks that skill.
- Give low scores when relevant evidence is unavailable.
- Evaluate every resume independently.
- Use decimal scores where appropriate, rounded to one decimal place.
- Select the resume with the highest score.
- Never invent qualifications, skills, projects or experience.

COLD EMAIL RULES:

- Write a professional, personalized email.
- Highlight 2-3 relevant skills or experiences from the selected resume.
- Do not exaggerate qualifications.
- Do not invent candidate or company names.
- Use the candidate's name if available in the evidence.
- Otherwise use [Your Name].
- Keep the email approximately 100-150 words.

OUTPUT RULES:

Return valid JSON only:

{
    "best_resume_id": "resume ID or null",
    "match_score_out_of_10": 8.5,
    "cold_email": {
        "subject": "Email subject",
        "body": "Complete email body"
    }
}
"""

        user_prompt = f"""
JOB DESCRIPTION:

{job_description}

AVAILABLE RESUME EVIDENCE:

{json.dumps(resume_context, ensure_ascii=False)}

Select the strongest resume and generate a personalized cold email.
Return only the requested JSON structure.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        response_text = response.choices[0].message.content

        if not response_text:
            raise ValueError("Groq returned an empty response.")

        return json.loads(response_text)


llm_service = LLMService()
