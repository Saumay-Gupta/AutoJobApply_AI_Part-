
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Literal

from app.schemas.resume_schema import ResumeIndexResponse

from app.services.resume_extraction_service import (
    resume_extraction_service
)

from app.services.chunking_service import chunking_service
from app.services.embedding_service import embedding_service
from app.services.vector_service import vector_service


router = APIRouter(
    prefix="/resumes",
    tags=["Resume Indexing"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}


@router.post(
    "/index",
    response_model=ResumeIndexResponse
)
async def index_resume(

    user_id: str = Form(...),
    resume_id: str = Form(...),

    resume_type: Literal[
        "java", "dotnet", "general"
    ] = Form(...),

    file: UploadFile = File(...)

):

    try:

        # Step 1: Validate file extension
        filename = file.filename or ""

        extension = "." + filename.rsplit(".", 1)[-1].lower() \
            if "." in filename else ""

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF, DOC and DOCX files are supported."
            )

        # Step 2: Read uploaded file
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded resume is empty."
            )

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file cannot exceed 10 MB."
            )

        # Step 3: Extract resume text
        resume_text = resume_extraction_service.extract_text(
            file_bytes,
            filename
        )

        if not resume_text or not resume_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in the resume."
            )

        # Step 4: Split resume into chunks
        chunks = chunking_service.split_resume(
            resume_text
        )

        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="Unable to generate resume chunks."
            )

        # Step 5: Generate embeddings
        embeddings = [
            embedding_service.generate_document_embedding(chunk)
            for chunk in chunks
        ]

        # Step 6: Store vectors in Qdrant
        stored_count = vector_service.replace_resume_chunks(
            user_id=user_id,
            resume_id=resume_id,
            resume_type=resume_type,
            chunks=chunks,
            embeddings=embeddings
        )

        return ResumeIndexResponse(
            user_id=user_id,
            resume_id=resume_id,
            resume_type=resume_type,
            total_chunks=stored_count,
            status="Completed",
            message="Resume successfully indexed in Qdrant."
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume indexing failed: {str(e)}"
        )

    finally:
        await file.close()
