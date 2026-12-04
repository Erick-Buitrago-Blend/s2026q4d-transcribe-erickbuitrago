from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Self


class Discovery:
    _instance: ClassVar[Discovery | None] = None

    def __new__(cls, filename: str) -> Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, filename: str) -> None:
        self.media_path = Path(filename.lower())


    # verificar media, no retiorna nada, solo verifica si existe ya la transcirpción

    def verify_media(self) -> None:
        subtitle_path = self.media_path.with_suffix(".sub")
        if subtitle_path.exists():
            raise FileExistsError(
                "This file has already been processed; do you want to overwrite "
                "the transcription?"
            )

    def get_media(self) -> Path:
        return self.media_path
