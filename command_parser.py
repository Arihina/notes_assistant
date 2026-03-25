import re


COMMANDS = {
    "create_note": ["создай заметку", "добавь заметку"],
    "show_notes": ["покажи заметки", "список заметок"]
}


def parse_command(text: str):
    text_lower = text.lower()

    for command, phrases in COMMANDS.items():
        for phrase in phrases:
            if phrase in text_lower:
                return {
                    "command": command,
                    "confidence": "high",
                    "original_text": text
                }

    return {
        "command": None,
        "confidence": "low",
        "original_text": text
    }


def extract_note_text(text: str):
    pattern = r"(создай заметку|добавь заметку)(.*)"
    match = re.search(pattern, text.lower())

    if match:
        return match.group(2).strip()

    return None
