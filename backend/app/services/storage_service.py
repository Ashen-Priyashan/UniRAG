import base64
import json
from collections.abc import Callable
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
from uuid import UUID

import httpx

from app.core.config import settings


BUCKET_NAME = "lecture-documents"
TUS_CHUNK_SIZE = 6 * 1024 * 1024


class StorageServiceError(RuntimeError):
    """Raised when Supabase Storage cannot complete an operation."""


class StorageService:
    def __init__(
        self,
        supabase_url: str | None = None,
        secret_key: str | None = None,
        storage_url: str | None = None,
        client_factory: Callable[..., httpx.Client] | None = None,
    ):
        self.supabase_url = settings.SUPABASE_URL if supabase_url is None else supabase_url
        self.secret_key = settings.SUPABASE_SECRET_KEY if secret_key is None else secret_key
        self.storage_url = settings.SUPABASE_STORAGE_URL if storage_url is None else storage_url
        self.client_factory = client_factory or httpx.Client

    def _api_base_url(self) -> str:
        if not self.supabase_url or not self.secret_key:
            raise StorageServiceError("Supabase Storage is not configured.")

        if self.storage_url:
            storage_base = self.storage_url.rstrip("/")
        else:
            project_url = urlsplit(self.supabase_url.rstrip("/"))
            host = project_url.netloc
            if host.endswith(".supabase.co"):
                host = host[: -len(".supabase.co")] + ".storage.supabase.co"
                storage_base = urlunsplit((project_url.scheme, host, "", "", ""))
            else:
                storage_base = self.supabase_url.rstrip("/")

        return f"{storage_base}/storage/v1"

    def _headers(self) -> dict[str, str]:
        return {"apikey": self.secret_key or ""}

    @staticmethod
    def _encode_metadata(metadata: dict[str, str]) -> str:
        return ",".join(
            f"{key} {base64.b64encode(value.encode('utf-8')).decode('ascii')}"
            for key, value in metadata.items()
        )

    @staticmethod
    def _check_response(response: httpx.Response) -> None:
        try:
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise StorageServiceError("Supabase Storage rejected the request.") from error

    def upload_document(
        self,
        content: bytes,
        user_id: UUID,
        document_id: UUID,
        filename: str,
    ) -> str:
        """Upload a PDF to a user-scoped private path using Supabase TUS."""
        if not content:
            raise StorageServiceError("Cannot store an empty PDF.")

        api_base = self._api_base_url()
        object_path = f"{user_id}/{document_id}.pdf"
        endpoint = f"{api_base}/upload/resumable"
        tus_headers = {
            **self._headers(),
            "Tus-Resumable": "1.0.0",
            "Upload-Length": str(len(content)),
            "Upload-Metadata": self._encode_metadata({
                "bucketName": BUCKET_NAME,
                "objectName": object_path,
                "contentType": "application/pdf",
                "cacheControl": "3600",
                "metadata": json.dumps({"filename": filename}),
            }),
        }

        try:
            with self.client_factory(timeout=httpx.Timeout(120.0, connect=10.0)) as client:
                response = client.post(endpoint, headers=tus_headers)
                self._check_response(response)
                location = response.headers.get("Location")
                if not location:
                    raise StorageServiceError("Supabase Storage returned no upload URL.")

                upload_url = urljoin(f"{endpoint}/", location)
                endpoint_origin = urlsplit(endpoint)
                upload_origin = urlsplit(upload_url)
                if (upload_origin.scheme, upload_origin.netloc) != (
                    endpoint_origin.scheme,
                    endpoint_origin.netloc,
                ):
                    raise StorageServiceError("Supabase Storage returned an unexpected upload URL.")

                offset = 0
                retry_count = 0
                while offset < len(content):
                    chunk = content[offset : offset + TUS_CHUNK_SIZE]
                    patch_headers = {
                        **self._headers(),
                        "Tus-Resumable": "1.0.0",
                        "Upload-Offset": str(offset),
                        "Content-Type": "application/offset+octet-stream",
                    }
                    try:
                        patch_response = client.patch(
                            upload_url,
                            headers=patch_headers,
                            content=chunk,
                        )
                        self._check_response(patch_response)
                        next_offset = int(patch_response.headers.get("Upload-Offset", offset + len(chunk)))
                        if next_offset <= offset or next_offset > len(content):
                            raise StorageServiceError("Supabase Storage returned an invalid upload offset.")
                        offset = next_offset
                        retry_count = 0
                    except (httpx.RequestError, StorageServiceError):
                        retry_count += 1
                        if retry_count > 3:
                            raise
                        head_response = client.head(
                            upload_url,
                            headers={**self._headers(), "Tus-Resumable": "1.0.0"},
                        )
                        self._check_response(head_response)
                        offset = int(head_response.headers.get("Upload-Offset", "-1"))
                        if offset < 0 or offset > len(content):
                            raise StorageServiceError("Supabase Storage returned an invalid upload offset.")

                if offset != len(content):
                    raise StorageServiceError("Supabase Storage did not receive the complete PDF.")
        except StorageServiceError:
            raise
        except (httpx.RequestError, ValueError) as error:
            raise StorageServiceError("Unable to upload the PDF to Supabase Storage.") from error

        return object_path

    def create_signed_url(self, object_path: str, expires_in: int = 300) -> str:
        api_base = self._api_base_url()
        bucket = quote(BUCKET_NAME, safe="")
        path = quote(object_path, safe="/")
        try:
            with self.client_factory(timeout=10.0) as client:
                response = client.post(
                    f"{api_base}/object/sign/{bucket}/{path}",
                    headers=self._headers(),
                    json={"expiresIn": expires_in},
                )
                self._check_response(response)
                signed_path = response.json().get("signedURL")
                if not isinstance(signed_path, str) or not signed_path:
                    raise StorageServiceError("Supabase Storage returned an invalid download URL.")
        except StorageServiceError:
            raise
        except (httpx.RequestError, KeyError, TypeError, ValueError) as error:
            raise StorageServiceError("Unable to create a document download link.") from error

        if signed_path.startswith(("http://", "https://")):
            return signed_path
        if signed_path.startswith("/storage/v1/"):
            return urljoin(self.supabase_url.rstrip("/") + "/", signed_path.lstrip("/"))
        return urljoin(api_base.rstrip("/") + "/", signed_path.lstrip("/"))

    def delete_document(self, object_path: str) -> None:
        api_base = self._api_base_url()
        bucket = quote(BUCKET_NAME, safe="")
        try:
            with self.client_factory(timeout=30.0) as client:
                response = client.request(
                    "DELETE",
                    f"{api_base}/object/{bucket}",
                    headers=self._headers(),
                    json={"prefixes": [object_path]},
                )
                if response.status_code != 404:
                    self._check_response(response)
        except StorageServiceError:
            raise
        except httpx.RequestError as error:
            raise StorageServiceError("Unable to delete the original PDF from Supabase Storage.") from error
