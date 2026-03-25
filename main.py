from services.notes import create_note, get_notes, complete_note, update_note
from deps import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from init_db import engine, Base
import os
from fastapi import FastAPI, UploadFile, File
from services.StT import transcribe_audio
from schemas import CompleteNoteRequest, GetNotesRequest, CreateNoteRequest, UpdateNoteRequest
from command_parser import parse_command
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


@app.post("/notes/create")
async def create_note_endpoint(
    data: CreateNoteRequest,
    db: AsyncSession = Depends(get_db)
):
    note = await create_note(db, data.author, data.text)

    return {
        "id": note.id,
        "author": note.author,
        "text": note.text,
        "status": note.status
    }


@app.post("/notes/list")
async def list_notes(
    data: GetNotesRequest,
    db: AsyncSession = Depends(get_db)
):
    notes = await get_notes(db, data.author)

    return [
        {
            "id": n.id,
            "text": n.text,
            "status": n.status
        }
        for n in notes
    ]


@app.post("/notes/complete")
async def complete_note_endpoint(
    data: CompleteNoteRequest,
    db: AsyncSession = Depends(get_db)
):
    await complete_note(db, data.author, data.note_id)

    return {"result": "Заметка отмечена выполненной"}


@app.post("/notes/update")
async def update_note_endpoint(
    data: UpdateNoteRequest,
    db: AsyncSession = Depends(get_db)
):
    await update_note(db, data.author, data.note_id, data.new_text)

    return {"result": "Заметка обновлена"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8443,
        ssl_keyfile="key.pem",
        ssl_certfile="cert.pem",
        reload=True
    )
