
from app.services.vector_service import vector_service


class RetrievalService:

    def retrieve_for_resumes(
        self,
        user_id: str,
        resume_ids: list[str],
        query_embedding: list[float],
        chunks_per_resume: int = 5
    ) -> list[dict]:

        retrieved_resumes = []

        # Avoid searching the same resume twice
        unique_resume_ids = list(dict.fromkeys(resume_ids))

        for resume_id in unique_resume_ids:

            points = vector_service.search_chunks_by_resume(
                user_id=user_id,
                resume_id=resume_id,
                query_embedding=query_embedding,
                limit=chunks_per_resume
            )

            chunks = []

            for point in points:
                payload = point.payload or {}

                chunks.append({
                    "chunk_index": payload.get("chunk_index"),
                    "content": payload.get("content", ""),
                    "similarity_score": point.score
                })

            retrieved_resumes.append({
                "resume_id": resume_id,
                "resume_type": (
                    points[0].payload.get("resume_type")
                    if points and points[0].payload
                    else None
                ),
                "total_retrieved_chunks": len(chunks),
                "chunks": chunks
            })

        return retrieved_resumes


retrieval_service = RetrievalService()
