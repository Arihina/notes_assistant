from enum import Enum
from pydantic import BaseModel
from typing import Optional


class ConfirmRequest(BaseModel):
    command: str
    author: str
    text: Optional[str] = None


class CommandEnum(str, Enum):
    create_note = "create_note"
    show_notes = "show_notes"
    complete_note = "complete_note"
    update_note = "update_note"


class CreateNoteRequest(BaseModel):
    author: str
    text: str


class GetNotesRequest(BaseModel):
    author: str


class CompleteNoteRequest(BaseModel):
    author: str
    note_id: int


class UpdateNoteRequest(BaseModel):
    author: str
    note_id: int
    new_text: str
