from sqlalchemy import Column, Integer, String, DateTime, Boolean, func, ForeignKey
from app.db.db_config import Base
from datetime import datetime
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)

    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)

    level_id = Column(ForeignKey("levels.id"))
    level = relationship("Level", back_populates="users", lazy="selectin")
    xp = Column(Integer, default=0)

    is_admin = Column(Boolean, default=False)

    created_at = Column(DateTime, default=func.now())

    # relationships
    words = relationship("UserWord", back_populates="user")
    tests = relationship("TestResult", back_populates="user")


class Level(Base):
    __tablename__ = "levels"

    id = Column(Integer, primary_key=True)

    name = Column(String, unique=True)  
    description = Column(String)

    # relationship
    users = relationship("User", back_populates="level")