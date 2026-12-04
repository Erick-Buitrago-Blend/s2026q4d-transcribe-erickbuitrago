from __future__ import annotations

import math
from pathlib import Path
from typing import ClassVar, Self

from s2026q4d_transcribe_erickbuitrago.services.transcriber import (
    TranscriptionSegment,
)


class SubtitleWriter:
    _instance: ClassVar[SubtitleWriter | None] = None

    def __new__(cls) -> Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_states"):
            self._states: dict[Path, tuple[float, int]] = {}

    def write_segment(self, segment: TranscriptionSegment, name: str) -> Path:
        output_path = Path(name).with_suffix(".sub")
        previous_end, subtitle_number = self._states.get(output_path, (0.0, 1))

        if (
            not math.isfinite(segment.start)
            or not math.isfinite(segment.end)
            or segment.start < 0
            or segment.start > segment.end
            or segment.start < previous_end
        ):
            raise ValueError(
                "Transcription segments must have valid times and be ordered "
                "without overlaps."
            )

        block = (
            f"{subtitle_number}\n"
            f"{self._format_timestamp(segment.start)} --> "
            f"{self._format_timestamp(segment.end)}\n"
            f"{segment.text.strip()}\n\n"
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        mode = "a" if output_path in self._states else "w"
        with output_path.open(mode, encoding="utf-8", newline="\n") as subtitle_file:
            subtitle_file.write(block)

        self._states[output_path] = (segment.end, subtitle_number + 1)
        return output_path

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        total_milliseconds = round(seconds * 1000)
        hours, remainder = divmod(total_milliseconds, 3_600_000)
        minutes, remainder = divmod(remainder, 60_000)
        whole_seconds, milliseconds = divmod(remainder, 1000)
        return (
            f"{hours:02}:{minutes:02}:{whole_seconds:02},"
            f"{milliseconds:03}"
        )
