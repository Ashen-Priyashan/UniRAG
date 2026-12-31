import base64
from uuid import UUID

import httpx
import pytest

from app.services.storage_service import StorageService, StorageServiceError, TUS_CHUNK_SIZE


PROJECT_URL = "https://project-ref.supabase.co"
SECRET_KEY = "sb_secret_test-only"
USER_ID = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
DOCUMENT_ID = UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")


def make_service(handler):
    transport = httpx.MockTransport(handler)
    return StorageService(
        supabase_url=PROJECT_URL,
        secret_key=SECRET_KEY,
        client_factory=lambda **kwargs: httpx.Client(transport=transport, **kwargs),
    )


def test_upload_uses_supabase_tus_with_user_scoped_path_and_chunks():
    requests = []
    offset = 0

    def handler(request):
        nonlocal offset
        requests.append(request)
        if request.method == "POST":
            assert request.url.path == "/storage/v1/upload/resumable"
            assert request.headers["apikey"] == SECRET_KEY
            assert request.headers["Upload-Length"] == str(TUS_CHUNK_SIZE + 4)
            metadata = {}
            for item in request.headers["Upload-Metadata"].split(","):
                key, value = item.strip().split(" ", 1)
                metadata[key] = base64.b64decode(value).decode("utf-8")
            assert metadata["bucketName"] == "lecture-documents"
            assert metadata["objectName"] == f"{USER_ID}/{DOCUMENT_ID}.pdf"
            return httpx.Response(
                201,
                headers={"Location": "https://project-ref.storage.supabase.co/storage/v1/upload/resumable/test-upload"},
                request=request,
            )

        assert request.method == "PATCH"
        assert request.headers["Upload-Offset"] == str(offset)
        offset += len(request.content)
        return httpx.Response(204, headers={"Upload-Offset": str(offset)}, request=request)

    service = make_service(handler)
    content = b"x" * (TUS_CHUNK_SIZE + 4)

    path = service.upload_document(content, USER_ID, DOCUMENT_ID, "lecture.pdf")

    assert path == f"{USER_ID}/{DOCUMENT_ID}.pdf"
    assert offset == len(content)
    assert [request.method for request in requests] == ["POST", "PATCH", "PATCH"]


def test_signed_url_and_delete_use_storage_api():
    requests = []
    object_path = f"{USER_ID}/{DOCUMENT_ID}.pdf"

    def handler(request):
        requests.append(request)
        if request.method == "POST":
            return httpx.Response(
                200,
                json={"signedURL": f"/object/sign/lecture-documents/{object_path}?token=abc"},
                request=request,
            )
        return httpx.Response(200, json={"message": "deleted"}, request=request)

    service = make_service(handler)

    signed_url = service.create_signed_url(object_path, expires_in=300)
    service.delete_document(object_path)

    assert signed_url == f"https://project-ref.storage.supabase.co/storage/v1/object/sign/lecture-documents/{object_path}?token=abc"
    assert requests[0].headers["apikey"] == SECRET_KEY
    assert requests[1].method == "DELETE"
    assert requests[1].read() == b'{"prefixes":["' + object_path.encode() + b'"]}'


def test_storage_operations_fail_clearly_when_not_configured():
    service = StorageService(supabase_url="", secret_key="")

    with pytest.raises(StorageServiceError, match="not configured"):
        service.create_signed_url(f"{USER_ID}/{DOCUMENT_ID}.pdf")
