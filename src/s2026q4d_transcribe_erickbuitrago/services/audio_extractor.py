from __future__ import annotations

import subprocess
from pathlib import Path
from typing import ClassVar, Self


class AudioExtractor:
    _instance: ClassVar[AudioExtractor | None] = None
    CHUNK_DURATION_SECONDS: ClassVar[int] = 300
    AUDIO_EXTENSIONS: ClassVar[frozenset[str]] = frozenset(
        {
            ".aac",
            ".aiff",
            ".alac",
            ".amr",
            ".flac",
            ".m4a",
            ".mp3",
            ".ogg",
            ".opus",
            ".wav",
            ".wma",
        }
    )

    def __new__(cls, media_path: str | Path) -> Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, media_path: str | Path) -> None:
        candidate_path = Path(media_path)
        if (
            candidate_path.suffix.lower() != ".mp4"
            and candidate_path.suffix.lower() not in self.AUDIO_EXTENSIONS
        ):
            raise ValueError("AudioExtractor only accepts .mp4 or supported audio files.")
        if not candidate_path.is_file():
            raise FileNotFoundError(f"Media file not found: {candidate_path}")
        self.media_path = candidate_path

    ## extrae audio con el formato que usar whisper y lo retorna particionado

    def extract_audio(self) -> list[Path]:
        if self.media_path.suffix.lower() != ".mp4":
            raise ValueError("Audio extraction is only supported for .mp4 video files.")

        audio_path = self.media_path.with_name(f"{self.media_path.stem}_audio.wav")
        self._run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(self.media_path),
                "-map",
                "0:a:0",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(audio_path),
            ],
            "The audio extraction went wrong.",
        )
        return self.split_audio(audio_path)


    ## particiona el audio
    def split_audio(self, audio_path: str | Path) -> list[Path]:
        audio_path = Path(audio_path)
        chunk_pattern = audio_path.with_name(f"{self.media_path.stem}_part_%03d.wav")
        for existing_chunk in audio_path.parent.glob(
            f"{self.media_path.stem}_part_*.wav"
        ):
            existing_chunk.unlink()
        self._run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(audio_path),
                "-f",
                "segment",
                "-segment_time",
                str(self.CHUNK_DURATION_SECONDS),
                "-reset_timestamps",
                "1",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                "-segment_format",
                "wav",
                str(chunk_pattern),
            ],
            "The audio splitting went wrong.",
        )
        return sorted(audio_path.parent.glob(f"{self.media_path.stem}_part_*.wav"))

    @staticmethod
    def _run_ffmpeg(command: list[str], failure_message: str) -> None:
        try:
            subprocess.run(
                command,
                check=True,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            print(failure_message)
            raise RuntimeError(failure_message) from error
