from datetime import timedelta
from minio import Minio
from minio.error import S3Error
import io
from app.core.config import settings

class StorageManager:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT.replace("http://", "").replace("https://", ""),
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=False # Dev mode
        )
        self.bucket = settings.MINIO_BUCKET
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self):
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def upload_file(self, file_data: bytes, object_name: str, content_type: str) -> str:
        """
        Uploads bytes to MinIO. Returns the object path.
        """
        result = self.client.put_object(
            self.bucket,
            object_name,
            io.BytesIO(file_data),
            len(file_data),
            content_type=content_type
        )
        return object_name

    def download_file(self, object_name: str) -> bytes:
        """
        Downloads file bytes from MinIO.
        """
        response = None
        try:
            response = self.client.get_object(self.bucket, object_name)
            return response.read()
        finally:
            if response:
                response.close()
                
    def get_presigned_url(self, object_name: str, expires: timedelta = timedelta(hours=1)) -> str:
        """
        Get a presigned URL for downloading.
        """
        return self.client.presigned_get_object(
            self.bucket,
            object_name,
            expires=expires,
        )

storage = StorageManager()
