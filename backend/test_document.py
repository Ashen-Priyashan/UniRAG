from app.services.document_service import DocumentService


document_service = DocumentService()

pdf_path = "../data/documents/Lecture 05 - Local Search.pdf"

result = document_service.extract_text(pdf_path)

print("\nPDF EXTRACTION RESULTS")
print("----------------------")

print(f"Total Pages: {result['total_pages']}")

for page in result["pages"]:
    print(f"\nPage {page['page_number']}:")
    print(page["text"])

print("\nPDF extraction completed successfully!")