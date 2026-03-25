from schemas import CommandEnum
import re


COMMANDS = {
    CommandEnum.create_note: {
        "phrases": ["создай заметку", "добавь заметку", "запиши"],
    },
    CommandEnum.show_notes: {
        "phrases": ["покажи заметки", "список заметок"],
    },
    CommandEnum.complete_note: {
        "phrases": ["заверши заметку", "отметь выполненной", "сделано"],
    },
    CommandEnum.update_note: {
        "phrases": ["обнови заметку", "измени заметку"],
    }
}


def parse_command(text: str):
    text_lower = text.lower()

    for command, data in COMMANDS.items():
        for phrase in data["phrases"]:
            if phrase in text_lower:
                return {
                    "command": command,
                    "original_text": text
                }

    return {
        "command": None,
        "original_text": text
    }


def extract_note_text(text: str):
    pattern = r"(создай заметку|добавь заметку)(.*)"
    match = re.search(pattern, text.lower())

    if match:
        return match.group(2).strip()

    return None
