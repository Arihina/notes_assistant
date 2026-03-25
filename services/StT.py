from faster_whisper import WhisperModel


model = WhisperModel("base", device="cpu")


def transcribe_audio(file_path: str) -> str:
    segments, _ = model.transcribe(file_path)
    text = " ".join([seg.text for seg in segments])
    return text.strip()
