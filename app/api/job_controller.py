
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException
)

from app.services.text_processing_service import text_processing_service
from app.services.ocr_service import ocr_service
from app.services.contact_extraction_service import contact_service
from app.services.job_matching_service import job_matching_service

from app.schemas.job_schema import (
    JobTextRequest,
    JobAnalysisResponse,
    ContactInformation
)


router = APIRouter(prefix="/jobs", tags=["Jobs"])


def process_job_description(
    user_id: str,
    resume_ids: list[str],
    job_description: str,
    input_type: str
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable job description found."
        )

    # Step 1: Extract contact information from original JD
    contacts = contact_service.extract_contacts(
        job_description
    )

    # Step 2: Clean job description
    cleaned_description = (
        text_processing_service.clean_job_description(
            job_description
        )
    )

    if len(cleaned_description) < 10:
        raise HTTPException(
            status_code=400,
            detail="Job description is too short after preprocessing."
        )

    # Step 3: Run resume matching pipeline
    try:
        matching_result = job_matching_service.analyze_job(
            user_id=user_id,
            resume_ids=resume_ids,
            job_description=cleaned_description
        )

    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail=str(e)
        )

    except Exception:
        # Avoid exposing API keys or internal error details
        print("JOB MATCHING ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Unable to analyse resumes. Please try again."
        )

    # Step 4: Return combined response
    return JobAnalysisResponse(
        user_id=user_id,
        input_type=input_type,
        extracted_job_description=cleaned_description,
        contact_information=ContactInformation(**contacts),
        matching_analysis=matching_result
    )


@router.post(
    "/analyze-text",
    response_model=JobAnalysisResponse
)
def analyze_text(request: JobTextRequest):

    return process_job_description(
        user_id=request.user_id,
        resume_ids=request.resume_ids,
        job_description=request.job_description,
        input_type="text"
    )


@router.post(
    "/analyze-image",
    response_model=JobAnalysisResponse
)
async def analyze_image(
    user_id: str = Form(...),
    resume_ids: str = Form(...),
    image: UploadFile = File(...)
):
    resume_id_list = [
        resume_id.strip()
        for resume_id in resume_ids.split(",")
        if resume_id.strip()
    ]

    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/jpg"
    ]

    try:
        if image.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail="Only JPG and PNG images are supported."
            )

        image_bytes = await image.read()

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty."
            )

        try:
            job_description = ocr_service.extract_text(
                image_bytes,
                content_type=image.content_type
            )

        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e)
            )

        except Exception:
            raise HTTPException(
                status_code=502,
                detail="Image extraction service failed. Please try again."
            )
        
        # print("IMAGE USER ID:", repr(user_id))
        # print("IMAGE RESUME IDS:", repr(resume_id_list))

        return process_job_description(
            user_id=user_id,
            resume_ids=resume_id_list,
            job_description=job_description,
            input_type="image"
        )

    finally:
        await image.close()
