import uuid
from dotenv import load_dotenv

load_dotenv()
import os
from qdrant_client import QdrantClient, models

class VectorService:

    def __init__(self):

        self.collection_name = "resume_chunks"

        url = os.getenv("QDRANT_URL")

        print("QDRANT URL:", repr(url))
        print("API KEY LOADED:", bool(os.getenv("QDRANT_API_KEY")))

        self.client = QdrantClient(
            url=url,
            api_key=os.getenv("QDRANT_API_KEY")
        )

        self.create_collection()

    def create_collection(self):

        collections = self.client.get_collections().collections

        exists = any(
            collection.name == self.collection_name
            for collection in collections
        )

        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=384,
                    distance=models.Distance.COSINE
                )
            )

        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="user_id",
            field_schema=models.PayloadSchemaType.KEYWORD
        )

        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="resume_id",
            field_schema=models.PayloadSchemaType.KEYWORD
        )

    def store_resume_chunks(
        self,
        user_id: str,
        resume_id: str,
        resume_type: str,
        chunks: list[str],
        embeddings: list[list[float]]
    ):

        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count mismatch")

        points = []

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):

            point_id = str(uuid.uuid4())

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "user_id": user_id,
                        "resume_id": resume_id,
                        "resume_type": resume_type,
                        "chunk_index": index,
                        "content": chunk
                    }
                )
            )

        if points:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

        return len(points)

    def search_resume_chunks(
        self,
        user_id: str,
        query_embedding: list[float],
        limit: int = 5
    ):

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="user_id",
                        match=models.MatchValue(value=user_id)
                    )
                ]
            ),
            limit=limit,
            with_payload=True
        )

        return results.points

    
    def delete_resume_chunks(
        self,
        user_id: str,
        resume_id: str
    ):

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="user_id",
                            match=models.MatchValue(value=user_id)
                        ),
                        models.FieldCondition(
                            key="resume_id",
                            match=models.MatchValue(value=resume_id)
                        )
                    ]
                )
            ),
            wait=True
        )

    def clear_all_embeddings(self):
        self.client.delete_collection(
            collection_name=self.collection_name
    )

        self.create_collection()

        return "All embeddings cleared successfully."

    def clear_user_embeddings(self, user_id: str):
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="user_id",
                            match=models.MatchValue(value=user_id)
                        )
                    ]
                )
            ),
            wait=True
    )
    def replace_resume_chunks(
        self,
        user_id,
        resume_id,
        resume_type,
        chunks,
        embeddings
    ):
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count mismatch")

        # Step 1: Find all existing points for this resume
        resume_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="user_id",
                    match=models.MatchValue(value=user_id)
                ),
                models.FieldCondition(
                    key="resume_id",
                    match=models.MatchValue(value=resume_id)
                )
            ]
        )

        old_point_ids = []
        offset = None

        while True:
            records, next_offset = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=resume_filter,
                limit=256,
                offset=offset,
                with_payload=False,
                with_vectors=False
            )

            old_point_ids.extend([record.id for record in records])

            if next_offset is None:
                break

            offset = next_offset

        # Step 2: Generate new points
        points = []

        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            points.append(
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        "user_id": user_id,
                        "resume_id": resume_id,
                        "resume_type": resume_type,
                        "chunk_index": index,
                        "content": chunk
                    }
                )
            )

        # Step 3: Insert new points first
        if points:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points,
                wait=True
            )

        # Step 4: Delete old points only after successful insertion
        if old_point_ids:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(
                    points=old_point_ids
                ),
                wait=True
            )

        return len(points)


    
    def search_chunks_by_resume(
        self,
        user_id: str,
        resume_id: str,
        query_embedding: list[float],
        limit: int = 5
    ):
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="user_id",
                        match=models.MatchValue(value=user_id)
                    ),
                    models.FieldCondition(
                        key="resume_id",
                        match=models.MatchValue(value=resume_id)
                    )
                ]
            ),
            limit=limit,
            with_payload=True,
            with_vectors=False
        )

        return results.points

vector_service = VectorService()
