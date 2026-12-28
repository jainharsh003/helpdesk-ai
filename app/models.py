from sqlalchemy import Column, Integer, String, Text, DateTime, func

from app.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, default="open")
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )