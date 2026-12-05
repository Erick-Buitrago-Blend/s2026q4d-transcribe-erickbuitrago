import argparse
from pathlib import Path

from s2026q4d_transcribe_erickbuitrago.services.audio_extractor import (
    AudioExtractor,
)
from s2026q4d_transcribe_erickbuitrago.services.discovery import Discovery
from s2026q4d_transcribe_erickbuitrago.services.subtitle_writer import SubtitleWriter
from s2026q4d_transcribe_erickbuitrago.services.transcriber import (
    Transcriber,
    TranscriptionSegment,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("media_path", type=Path, help="Path to the media file")
    args = parser.parse_args()

    #directorio
    media_directory = args.media_path.parent

    #archivo
    file_name = args.media_path.name

    ## obtiene la media y verifica
    discovery: Discovery = Discovery(str(media_directory / file_name))

    try:
        discovery.verify_media()
    except FileExistsError as e:
        print(e)
        if input("This file has already been processed; do you want to overwrite the transcription? (y/n): ").strip().lower() != "y":
            print("Operation cancelled.")
            return

    # reconstruye el path del archivo y se lo pasa a AudioExtractor
    media: Path = media_directory / file_name
    extractor = AudioExtractor(media)

    # verifica si es video para cextraer audio o si ya es audio solo particiona
    if media.suffix.lower() == ".mp4":
        audio_chunks: list[Path] = extractor.extract_audio()
    elif media.suffix.lower() in AudioExtractor.AUDIO_EXTENSIONS:
        audio_chunks: list[Path] = extractor.split_audio(media)
    else:
        parser.error(
            "Unsupported media type. Provide an .mp4 video or a supported audio file."
        )

    # le pasa cada chunk de audio a transcribe de whisper y este por cada chunk genera muchos fragmentos mas pequeños
    # de transcripciones y por cada uno de esos, los appendea a transcription_segments
    whisper = Transcriber()
    transcription_segments: list[TranscriptionSegment] = []

    for chunk_index, audio_chunk in enumerate(audio_chunks):
        chunk_offset = chunk_index * AudioExtractor.CHUNK_DURATION_SECONDS
        for segment in whisper.transcribe(audio_chunk):
            transcription_segments.append(
                TranscriptionSegment(
                    start=segment.start + chunk_offset,
                    end=segment.end + chunk_offset,
                    text=segment.text,
                )
            )

    #iniciliza el escritor de subtitulos
    subtitle_writer = SubtitleWriter()

    # crea el archivo vacío .sub con el nombre del video/audio
    transcriptionFile: Path = media_directory / Path(file_name).with_suffix(".sub")

    # Le pasa cada segmento transcrito a SubtitleWriter para unirlos en un archivo.
    for segment in transcription_segments:
        subtitle_writer.write_segment(segment, transcriptionFile)

    print(f"Transcription completed. Subtitles saved to {transcriptionFile}")