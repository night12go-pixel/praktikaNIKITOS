"""Загрузка картинок товаров. Тип файла определяется по содержимому, а не по имени."""
import uuid
from pathlib import Path

from flask import current_app

MAX_BYTES = 2 * 1024 * 1024


def detect_type(head):
    """Определяем формат по первым байтам (сигнатурам). Имя файла от пользователя не доверяем."""
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"GIF87a") or head.startswith(b"GIF89a"):
        return "gif"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    return None


def _folder():
    folder = Path(current_app.static_folder) / "uploads"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def save_upload(file_storage):
    """Сохраняет файл под случайным именем. Возвращает путь относительно static/."""
    data = file_storage.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Файл больше 2 МБ.")
    ext = detect_type(data[:12])
    if ext is None:
        raise ValueError("Допустимы только изображения PNG, JPG, GIF или WEBP.")
    name = f"{uuid.uuid4().hex}.{ext}"        # случайное имя: нельзя подменить путь или перезаписать чужой файл
    (_folder() / name).write_bytes(data)
    return f"uploads/{name}"


def delete_upload(rel_path):
    """Удаляет только загруженные админом файлы, встроенные картинки магазина не трогает."""
    if rel_path and rel_path.startswith("uploads/"):
        path = _folder() / Path(rel_path).name
        if path.exists():
            path.unlink()
