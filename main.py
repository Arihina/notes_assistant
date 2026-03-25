from services.notes import create_note, get_notes
from deps import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from init_db import engine, Base
import os
from fastapi import FastAPI, UploadFile, File
from typing import Optional
from services.StT import transcribe_audio
from schemas import ConfirmRequest
from command_parser import parse_command, extract_note_text
import uvicorn
import shutil
import uuid


async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/voice/file")
async def upload_audio(file: UploadFile = File(...)):
    file_id = str(uuid.uuid4())
    file_path = f"/tmp/{file_id}.wav"

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        text = transcribe_audio(file_path)
        parsed = parse_command(text)

        if parsed["command"]:
            return {
                "status": "recognized",
                "text": text,
                "command": parsed["command"],
                "needs_confirmation": True
            }
        else:
            return {
                "status": "not_recognized",
                "text": text,
                "suggest_edit": True
            }

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@app.post("/voice/confirm")
async def confirm_command(
        data: ConfirmRequest,
        db: AsyncSession = Depends(get_db)):
    command = data.command
    author = data.author
    text = data.text

    if command == "create_note":
        if not text:
            return {"error": "Нет текста заметки"}

        note_text = extract_note_text(text)

        if not note_text:
            return {"error": "Не удалось извлечь текст заметки"}

        note = await create_note(db, author, note_text)

        return {
            "result": "Заметка создана",
            "note": {
                "id": note.id,
                "author": note.author,
                "text": note.text,
                "status": note.status
            }
        }

    elif command == "show_notes":
        notes = await get_notes(db, author)

        return {
            "notes": [
                {
                    "id": n.id,
                    "text": n.text,
                    "status": n.status
                }
                for n in notes
            ]
        }

    return {"error": "Unknown command"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8443,
        ssl_keyfile="key.pem",
        ssl_certfile="cert.pem",
        reload=True
    )
