import argparse
from pathlib import Path

from s2026q4d_transcribe_erickbuitrago.services.audio_extractor import (
    AudioExtractor,
)
from s2026q4d_transcribe_erickbuitrago.services.discovery import Discovery


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("media_path", type=Path, help="Path to the media file")
    args = parser.parse_args()

    #directorio
    media_directory = args.media_path.parent

    #archivo
    file_name = args.media_path.name

    ## obtiene la media y verifica
    discovery: Discovery = Discovery(file_name)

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

