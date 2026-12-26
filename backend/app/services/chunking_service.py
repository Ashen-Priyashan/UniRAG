class ChunkingService:

    def __init__(
        self,
        chunk_size: int = 200,
        chunk_overlap: int = 30
    ):
        if chunk_size <= 0:
            raise ValueError("Chunk size must be greater than zero.")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def create_chunks(
        self,
        pages: list[dict],
        document_id: str,
        document_metadata: dict | None = None
    ) -> list[dict]:

        words_with_pages = []

        for page in pages:
            page_number = page["page_number"]
            page_text = page["text"]

            words = page_text.split()

            for word in words:
                words_with_pages.append({
                    "word": word,
                    "page_number": page_number
                })

        chunks = []

        step_size = self.chunk_size - self.chunk_overlap

        for start in range(0, len(words_with_pages), step_size):

            end = start + self.chunk_size

            chunk_words = words_with_pages[start:end]

            if not chunk_words:
                break

            chunk_text = " ".join(
                item["word"] for item in chunk_words
            )

            page_numbers = sorted({
                item["page_number"] for item in chunk_words
            })

            chunks.append({
                "chunk_id": f"{document_id}_chunk_{len(chunks) + 1}",
                "document_id": document_id,
                "chunk_index": len(chunks),
                "text": chunk_text,
                "word_count": len(chunk_words),
                "page_numbers": page_numbers,
                "start_page": page_numbers[0],
                "end_page": page_numbers[-1],
                "document_metadata": document_metadata or {}
            })

            if end >= len(words_with_pages):
                break

        return chunks