from sqlalchemy import Column, Integer, String, Boolean
from init_db import Base


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    author = Column(String, nullable=False)
    text = Column(String, nullable=False)
    status = Column(Boolean, default=False)
    # topic = Column(String, nullable=False)
