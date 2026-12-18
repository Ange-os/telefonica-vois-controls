from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, status, UploadFile

from app.config import settings

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAGIC = (
    (b"\xff\xd8\xff", ".jpg"),
    (b"\x89PNG\r\n\x1a\n", ".png"),
    (b"GIF87a", ".gif"),
    (b"GIF89a", ".gif"),
)
MAX_BYTES = 5 * 1024 * 1024


def upload_root() -> Path:
    path = Path(settings.upload_dir)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent.parent / path
    return path


def novedades_dir() -> Path:
    dest = upload_root() / "novedades"
    dest.mkdir(parents=True, exist_ok=True)
    return dest


def ensure_upload_dirs() -> Path:
    root = upload_root()
    (root / "novedades").mkdir(parents=True, exist_ok=True)
    return root


def _ext_from_bytes(data: bytes) -> str | None:
    for prefix, ext in MAGIC:
        if data.startswith(prefix):
            return ext
    if len(data) >= 12 and data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    return None


async def save_novedad_image(archivo: UploadFile) -> str:
    data = await archivo.read()
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El archivo está vacío")
    if len(data) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La imagen no puede superar 5 MB",
        )
    ext = _ext_from_bytes(data)
    if not ext:
        declared = ALLOWED_TYPES.get((archivo.content_type or "").lower())
        if not declared:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Formato no válido. Usá JPG, PNG, WEBP o GIF",
            )
        ext = declared
    name = f"{uuid4().hex}{ext}"
    dest = novedades_dir() / name
    dest.write_bytes(data)
    return f"/media/novedades/{name}"
