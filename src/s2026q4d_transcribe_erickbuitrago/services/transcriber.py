from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar, Self

from faster_whisper import WhisperModel


@dataclass(frozen=True, slots=True)
class TranscriptionSegment:
    start: float
    end: float
    text: str


class Transcriber:
    _instance: ClassVar[Transcriber | None] = None

    def __new__(cls) -> Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_model"):
            self._model: WhisperModel | None = None

    def transcribe(self, audio_path: Path) -> list[TranscriptionSegment]:
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        model = self._get_model()
        segments, _ = model.transcribe(str(audio_path))
        return [
            TranscriptionSegment(
                start=segment.start,
                end=segment.end,
                text=segment.text,
            )
            for segment in segments
        ]

    def _get_model(self) -> WhisperModel:
        if self._model is None:
            self._model = WhisperModel("medium", device="cpu", compute_type="int8")
        return self._model
