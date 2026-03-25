from models import Note
from sqlalchemy import select, update


async def create_note(session, author: str, text: str):
    note = Note(author=author, text=text, status=False)
    session.add(note)
    await session.commit()
    await session.refresh(note)
    return note


async def get_notes(session, author: str):
    result = await session.execute(
        select(Note).where(Note.author == author)
    )
    return result.scalars().all()


async def complete_note(session, author: str, text: str):
    stmt = (
        update(Note)
        .where(Note.author == author)
        .where(Note.text.contains(text))
        .values(status=True)
    )
    await session.execute(stmt)
    await session.commit()
