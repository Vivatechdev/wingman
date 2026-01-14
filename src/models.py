from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from .database import Base
import datetime
import uuid

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    # in a real app, we would have email, hashed_password, etc.
    # checking quota requires knowing the user.
    plan_type = Column(String, default="Free")

    analyses = relationship("Analysis", back_populates="user")

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="processing")

    # Store aware datetime or naive UTC.
    # Using lambda to ensure it is called at insertion time.
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))

    image_paths = Column(JSON, default=list)
    extracted_chat_json = Column(JSON, nullable=True)
    ai_output_json = Column(JSON, nullable=True)

    user = relationship("User", back_populates="analyses")
