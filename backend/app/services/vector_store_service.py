import json
from pathlib import Path

import chromadb


class VectorStoreService:

    def __init__(
        self,
        collection_name: str = "unirag_lectures",
        persist_directory: str | Path | None = None
    ):
        if persist_directory is None:
            persist_directory = (
                Path(__file__).resolve().parents[2]
                / "data"
                / "chroma_db"
            )

        self.client = chromadb.PersistentClient(
            path=str(persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(
        self,
        chunks: list[dict],
        embeddings: list[list[float]]
    ) -> None:

        if len(chunks) != len(embeddings):
            raise ValueError(
                "The number of chunks must match the number of embeddings."
            )

        if not chunks:
            return

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:

            required_fields = [
                "chunk_id",
                "document_id",
                "text"
            ]

            for field in required_fields:
                if field not in chunk:
                    raise ValueError(
                        f"Missing required chunk field: {field}"
                    )

            metadata = {
                "document_id": chunk["document_id"],
                "chunk_index": chunk["chunk_index"],
                "word_count": chunk["word_count"],
                "page_numbers": json.dumps(chunk["page_numbers"]),
                "start_page": chunk["start_page"],
                "end_page": chunk["end_page"],
                "document_metadata": json.dumps(
                    chunk.get("document_metadata", {})
                )
            }

            ids.append(chunk["chunk_id"])
            documents.append(chunk["text"])
            metadatas.append(metadata)

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
        document_id: str | None = None,
        allowed_document_ids: list[str] | None = None,
    ) -> list[dict]:

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if n_results <= 0:
            raise ValueError("Number of results must be greater than zero.")

        collection_count = self.collection.count()

        if collection_count == 0:
            return []

        query_filter = None

        if document_id:
            query_filter = {"document_id": document_id}
        elif allowed_document_ids is not None:
            if not allowed_document_ids:
                return []
            query_filter = {"document_id": {"$in": allowed_document_ids}}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, collection_count),
            where=query_filter,
            include=["documents", "metadatas", "distances"]
        )

        search_results = []

        for index in range(len(results["ids"][0])):

            metadata = results["metadatas"][0][index]

            search_results.append({
                "chunk_id": results["ids"][0][index],
                "text": results["documents"][0][index],
                "metadata": self._restore_metadata(metadata),
                "distance": results["distances"][0][index]
            })

        return search_results

    def get_document(self, document_id: str) -> list[dict]:

        results = self.collection.get(
            where={"document_id": document_id},
            include=["documents", "metadatas"]
        )

        documents = []

        for index, chunk_id in enumerate(results["ids"]):

            documents.append({
                "chunk_id": chunk_id,
                "text": results["documents"][index],
                "metadata": self._restore_metadata(
                    results["metadatas"][index]
                )
            })

        documents.sort(
            key=lambda item: item["metadata"]["chunk_index"]
        )

        return documents

    def delete_document(self, document_id: str) -> None:

        self.collection.delete(
            where={"document_id": document_id}
        )

    @staticmethod
    def _restore_metadata(metadata: dict) -> dict:

        restored = metadata.copy()

        restored["page_numbers"] = json.loads(
            restored["page_numbers"]
        )

        restored["document_metadata"] = json.loads(
            restored["document_metadata"]
        )

        return restored
