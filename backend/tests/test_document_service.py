import pytest
import pymupdf

from app.services.document_service import DocumentService


def test_extract_text_success(tmp_path):

    pdf_path = tmp_path / "sample.pdf"

    document = pymupdf.open()

    page1 = document.new_page()
    page1.insert_text((50, 50), "Introduction to Data Structures")

    page2 = document.new_page()
    page2.insert_text((50, 50), "Types of Data Structures")

    document.save(pdf_path)
    document.close()

    service = DocumentService()

    result = service.extract_text(str(pdf_path))

    assert result["total_pages"] == 2

    assert result["pages"][0]["page_number"] == 1
    assert "Introduction to Data Structures" in result["pages"][0]["text"]

    assert result["pages"][1]["page_number"] == 2
    assert "Types of Data Structures" in result["pages"][1]["text"]


def test_extract_text_invalid_pdf(tmp_path):

    invalid_pdf = tmp_path / "invalid.pdf"
    invalid_pdf.write_text("This is not a valid PDF file.")

    service = DocumentService()

    with pytest.raises(RuntimeError, match="Failed to extract PDF text"):
        service.extract_text(str(invalid_pdf))