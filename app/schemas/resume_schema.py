
from pydantic import BaseModel


class ResumeIndexResponse(BaseModel):

    user_id: str
    resume_id: str
    resume_type: str
    total_chunks: int
    status: str
    message: str
