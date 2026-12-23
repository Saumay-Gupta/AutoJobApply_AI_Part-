from app.services.embedding_service import embedding_service
from app.services.vector_service import vector_service

class MatchingService:

    def match_resumes(self, user_id, job_text):

        # 1. Generate job embedding
        job_vector = embedding_service.embed_job(
            job_text
        )

        # 2. Search Qdrant
        results = vector_service.search_resumes(
            user_id=user_id,
            job_vector=job_vector,
            limit=3
        )

        # 3. Rank resumes
        ranked_resumes = []

        for result in results:

            ranked_resumes.append({
                "resume_id": result.payload["resume_id"],
                "resume_type": result.payload["resume_type"],
                "similarity_score": round(
                    result.score * 100, 2
                )
            })

        return ranked_resumes


matching_service = MatchingService()
