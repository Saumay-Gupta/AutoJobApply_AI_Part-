
from pydantic import BaseModel, Field


class JobTextRequest(BaseModel):
    user_id: str
    resume_ids: list[str] = Field(min_length=1)
    job_description: str = Field(min_length=10)


class ContactInformation(BaseModel):
    emails: list[str]
    phone_numbers: list[str]
    message: str | None = None


class JobAnalysisResponse(BaseModel):
    user_id: str
    input_type: str
    extracted_job_description: str
    contact_information: ContactInformation
    matching_analysis: dict
