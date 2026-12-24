import os
import re
import pymupdf


class DocumentService:

    def extract_text(self, file_path: str) -> dict:

        try:
            with pymupdf.open(file_path) as document:
                file_size = os.path.getsize(file_path)

                return self._extract_pages(
                    document,
                    file_size
                )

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

                return self._extract_pages(
                    document,
                    len(file_content)
                )

        except ValueError:
            raise

        except Exception as error:
            raise RuntimeError(
                f"Failed to extract PDF text: {error}"
            ) from error

    def clean_text(self, text: str) -> str:

        if not text:
            return ""

        text = text.replace("\r\n", "\n").replace("\r", "\n")

        text = re.sub(
            r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]",
            "",
            text
        )

        text = re.sub(r"[^\S\n]+", " ", text)

        lines = [line.strip() for line in text.split("\n")]

        text = "\n".join(lines)

        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def extract_metadata(self, document, file_size: int) -> dict:

        pdf_metadata = document.metadata or {}

        return {
            "title": pdf_metadata.get("title") or None,
            "author": pdf_metadata.get("author") or None,
            "subject": pdf_metadata.get("subject") or None,
            "keywords": pdf_metadata.get("keywords") or None,
            "creator": pdf_metadata.get("creator") or None,
            "producer": pdf_metadata.get("producer") or None,
            "creation_date": pdf_metadata.get("creationDate") or None,
            "modification_date": pdf_metadata.get("modDate") or None,
            "page_count": len(document),
            "file_size_bytes": file_size
        }

    def _extract_pages(self, document, file_size: int):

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

        metadata = self.extract_metadata(
            document,
            file_size
        )

        return {
            "total_pages": len(extracted_pages),
            "pages": extracted_pages,
            "metadata": metadata
        }