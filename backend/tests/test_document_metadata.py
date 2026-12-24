import pymupdf

from app.services.document_service import DocumentService


service = DocumentService()


def create_sample_pdf(pdf_path, metadata=None):
    document = pymupdf.open()

    page = document.new_page()
    page.insert_text((50, 50), "Introduction to Machine Learning")

    if metadata:
        document.set_metadata(metadata)

    document.save(pdf_path)
    document.close()


def test_extract_pdf_metadata(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    metadata = {
        "title": "Introduction to Machine Learning",
        "author": "Dr. Silva",
        "subject": "Machine Learning",
        "keywords": "AI, ML, Deep Learning",
        "creator": "Microsoft Word",
        "producer": "PyMuPDF",
        "creationDate": "D:20260110120000",
        "modDate": "D:20260111100000"
    }

    create_sample_pdf(pdf_path, metadata)

    result = service.extract_text(str(pdf_path))

    extracted_metadata = result["metadata"]

    assert extracted_metadata["title"] == "Introduction to Machine Learning"
    assert extracted_metadata["author"] == "Dr. Silva"
    assert extracted_metadata["subject"] == "Machine Learning"
    assert extracted_metadata["keywords"] == "AI, ML, Deep Learning"
    assert extracted_metadata["creator"] == "Microsoft Word"
    assert extracted_metadata["producer"] == "PyMuPDF"
    assert extracted_metadata["creation_date"] == "D:20260110120000"
    assert extracted_metadata["modification_date"] == "D:20260111100000"


def test_extract_missing_metadata(tmp_path):
    pdf_path = tmp_path / "no_metadata.pdf"

    create_sample_pdf(pdf_path)

    result = service.extract_text(str(pdf_path))

    metadata = result["metadata"]

    assert metadata["title"] is None
    assert metadata["author"] is None
    assert metadata["subject"] is None


def test_extract_page_count(tmp_path):
    pdf_path = tmp_path / "multiple_pages.pdf"

    document = pymupdf.open()

    document.new_page()
    document.new_page()
    document.new_page()

    document.save(pdf_path)
    document.close()

    result = service.extract_text(str(pdf_path))

    assert result["metadata"]["page_count"] == 3
    assert result["total_pages"] == 3


def test_extract_file_size(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    create_sample_pdf(pdf_path)

    result = service.extract_text(str(pdf_path))

    expected_size = pdf_path.stat().st_size

    assert result["metadata"]["file_size_bytes"] == expected_size


def test_extract_metadata_from_bytes(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    metadata = {
        "title": "Deep Learning",
        "author": "UniRAG Test"
    }

    create_sample_pdf(pdf_path, metadata)

    file_content = pdf_path.read_bytes()

    result = service.extract_text_from_bytes(file_content)

    extracted_metadata = result["metadata"]

    assert extracted_metadata["title"] == "Deep Learning"
    assert extracted_metadata["author"] == "UniRAG Test"
    assert extracted_metadata["page_count"] == 1
    assert extracted_metadata["file_size_bytes"] == len(file_content)
