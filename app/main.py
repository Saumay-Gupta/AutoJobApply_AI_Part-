from fastapi import FastAPI

from app.api.job_controller import router as job_router
from app.api.resume_controller import router as resume_router

app = FastAPI(
    title="AI Resume Matcher",
    version="1.0.0"
)

app.include_router(job_router)
app.include_router(resume_router)


@app.get("/")
def home():
    return {
        "message": "AI Resume Matcher API is running"
    }
