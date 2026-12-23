from fastapi import Depends, FastAPI

from app.api.job_controller import router as job_router
from app.api.resume_controller import router as resume_router
from app.api.security import require_api_key

app = FastAPI(
    title="AI Resume Matcher",
    version="1.0.0"
)

app.include_router(job_router, dependencies=[Depends(require_api_key)])
app.include_router(resume_router, dependencies=[Depends(require_api_key)])


@app.get("/")
def home():
    return {
        "message": "AI Resume Matcher API is running"
    }
