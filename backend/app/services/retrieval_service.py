from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class RetrievalService:

    def __init__(
        self,
        embedding_service=None,
        vector_store_service=None
    ):
        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        self.vector_store_service = (
            vector_store_service or VectorStoreService()
        )

    def retrieve(
        self,
        query: str,
        n_results: int = 5,
        document_id: str | None = None,
        allowed_document_ids: list[str] | None = None,
    ) -> list[dict]:

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        # Step 1: Generate query embedding
        query_embedding = (
            self.embedding_service.generate_query_embedding(query)
        )

        # Step 2: Search ChromaDB
        results = self.vector_store_service.search(
            query_embedding=query_embedding,
            n_results=n_results,
            document_id=document_id,
            allowed_document_ids=allowed_document_ids,
        )

        return results
