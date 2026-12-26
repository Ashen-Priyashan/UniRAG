from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class IngestionService:

    def __init__(
        self,
        chunking_service=None,
        embedding_service=None,
        vector_store_service=None
    ):
        self.chunking_service = (
            chunking_service or ChunkingService()
        )

        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        self.vector_store_service = (
            vector_store_service or VectorStoreService()
        )

    def ingest_document(
        self,
        pages: list[dict],
        document_id: str,
        document_metadata: dict | None = None
    ) -> dict:

        if not pages:
            raise ValueError("Document contains no pages.")

        # Step 1: Split extracted text into chunks
        chunks = self.chunking_service.create_chunks(
            pages=pages,
            document_id=document_id,
            document_metadata=document_metadata
        )

        if not chunks:
            raise ValueError("No text content found in the document.")

        # Step 2: Generate embeddings for chunks
        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        embeddings = self.embedding_service.generate_embeddings(
            texts
        )

        # Step 3: Store chunks and embeddings
        self.vector_store_service.add_documents(
            chunks=chunks,
            embeddings=embeddings
        )

        return {
            "document_id": document_id,
            "total_chunks": len(chunks),
            "total_embeddings": len(embeddings),
            "status": "completed"
        }