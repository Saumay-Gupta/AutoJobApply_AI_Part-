
from app.services.embedding_service import embedding_service
from app.services.retrieval_service import retrieval_service
from app.services.llm_service import llm_service


class JobMatchingService:

    
    def analyze_job(
        self,
        user_id: str,
        resume_ids: list[str],
        job_description: str
    ) -> dict:

        try:
            # Step 1: Generate JD embedding
            query_embedding = (
                embedding_service.generate_query_embedding(
                    job_description
                )
            )
            # Step 2: Retrieve relevant chunks
            retrieved_resumes = (
                retrieval_service.retrieve_for_resumes(
                    user_id=user_id,
                    resume_ids=resume_ids,
                    query_embedding=query_embedding,
                    chunks_per_resume=5
                )
            )
            # Step 3: Check evidence
            has_evidence = any(
                resume["chunks"]
                for resume in retrieved_resumes
            )

            if not has_evidence:
                raise ValueError(
                    "No indexed resume evidence found for the supplied resume IDs."
                )

            # Step 4: Groq analysis

            analysis = llm_service.analyze_resumes(
                job_description=job_description,
                retrieved_resumes=retrieved_resumes
            )
            return analysis

        except Exception:
            import traceback

            print("\n========== MATCHING SERVICE ERROR ==========")
            traceback.print_exc()
            print("============================================\n")

            raise


    
job_matching_service = JobMatchingService()
