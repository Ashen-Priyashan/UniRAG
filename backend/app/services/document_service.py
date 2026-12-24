import pymupdf


class DocumentService:

    def extract_text(self, file_path: str) -> dict:

        try:
            with pymupdf.open(file_path) as document:
                return self._extract_pages(document)

        except ValueError:
            raise

        except Exception as error:
            raise RuntimeError(
                f"Failed to extract PDF text: {error}"
            ) from error

    def extract_text_from_bytes(self, file_content: bytes) -> dict:

        try:
            with pymupdf.open(
                stream=file_content,
                filetype="pdf"
            ) as document:

                return self._extract_pages(document)

        except ValueError:
            raise

        except Exception as error:
            raise RuntimeError(
                f"Failed to extract PDF text: {error}"
            ) from error

    def _extract_pages(self, document):

        if document.is_encrypted:
            raise ValueError(
                "Encrypted PDF documents are not supported."
            )

        if len(document) == 0:
            raise ValueError(
                "The PDF document contains no pages."
            )

        extracted_pages = []

        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text("text")

            extracted_pages.append({
                "page_number": page_number,
                "text": page_text.strip()
            })

        return {
            "total_pages": len(extracted_pages),
            "pages": extracted_pages
        }