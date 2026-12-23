
from sentence_transformers import SentenceTransformer


class EmbeddingService:

    def __init__(self):

        self.model_name = "BAAI/bge-small-en-v1.5"

        # Load model only once
        self.model = SentenceTransformer(
            self.model_name
        )

    def generate_document_embedding(self, text: str) -> list[float]:

        embedding = self.model.encode(
            text,
            normalize_embeddings=True
        )

        return embedding.tolist()

    def generate_query_embedding(self, text: str) -> list[float]:

        query_text = (
            "Represent this sentence for searching relevant passages: "
            + text
        )

        embedding = self.model.encode(
            query_text,
            normalize_embeddings=True
        )

        return embedding.tolist()


embedding_service = EmbeddingService()
