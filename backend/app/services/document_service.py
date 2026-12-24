import re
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

    def clean_text(self, text: str) -> str:

        if not text:
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Remove unwanted control characters while preserving tabs and newlines
        text = re.sub(
            r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]",
            "",
            text
        )

        # Replace multiple spaces and tabs with a single space
        text = re.sub(r"[^\S\n]+", " ", text)

        # Remove unnecessary spaces at the beginning and end of each line
        lines = [line.strip() for line in text.split("\n")]

        text = "\n".join(lines)

        # Reduce excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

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

            cleaned_text = self.clean_text(page_text)

            extracted_pages.append({
                "page_number": page_number,
                "text": cleaned_text
            })

        return {
            "total_pages": len(extracted_pages),
            "pages": extracted_pages
        }
