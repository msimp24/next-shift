from sqlalchemy import Column, Integer, String, Enum, ForeignKey, JSON, Text, Boolean
from sqlalchemy.orm import relationship
from src.db.database import Base
import uuid

class User(Base):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True)
    hashed_password = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    profile_complete = Column(Boolean, default=False)
    role = Column(Enum("athlete", "mentor", "admin", name="user_roles"))
    athlete_profile = relationship("AthleteProfile", back_populates="user", uselist=False)
    mentor_profile = relationship("MentorProfile", back_populates="user", uselist=False)
    
class AthleteProfile(Base):
    __tablename__="athlete_profile"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), unique=True)
    sport = Column(String)
    age = Column(Integer)
    degree = Column(String)
    interests = Column(JSON)
    years_pro = Column(Integer)
    bio = Column(Text)
    certifications = Column(JSON)
    user = relationship("User", back_populates="athlete_profile")   
    
class MentorProfile(Base):
    __tablename__="mentor_profile"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), unique=True)
    first_name =Column(String)
    last_name = Column(String)
    degree = Column(JSON)
    job_history = Column(JSON)
    current_career = Column(String)
    location = Column(String)
    age = Column(Integer)
    skills = Column(JSON)
    bio=Column(Text)
    expertise = Column(String)
    user = relationship("User", back_populates="mentor_profile")   