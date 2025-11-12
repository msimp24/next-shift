from sqlalchemy import Column, Integer, String, Enum, ForeignKey, JSON, Text, Boolean, Table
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
    
mentor_career_path = Table(
    "mentor_careerpath",
    Base.metadata,
    Column("mentor_id", String(36), ForeignKey("mentor_profile.id")),
    Column("career_path_id", String(36), ForeignKey("career_paths.id"))
)

athlete_career_path = Table(
    "athlete_career_path",
    Base.metadata,
    Column("athlete_id", String(36), ForeignKey("athlete_profile.id")),
    Column("career_path_id", String(36), ForeignKey("career_paths.id"))
)
    
class AthleteProfile(Base):
    __tablename__="athlete_profile"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), unique=True)
    sport = Column(String)
    age = Column(Integer)
    degrees = Column(JSON)
    interests = Column(JSON)
    years_pro = Column(Integer)
    bio = Column(Text)
    certifications = Column(JSON)
    current_location = Column(String)
    desired_location = Column(JSON)
    soft_skills = Column(JSON)
    hard_skills = Column(JSON)
    user = relationship("User", back_populates="athlete_profile")  
    career_paths = relationship(
    "CareerPath",
    secondary=athlete_career_path,
    back_populates="athletes"
)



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
    career_paths = relationship(
    "CareerPath",
    secondary=mentor_career_path,
    back_populates="mentors"
)
    


class CareerPath(Base):
    __tablename__ = "career_paths"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, unique=True)  
    description = Column(Text)
    required_skills = Column(JSON)       
    education = Column(JSON)            
    industries = Column(JSON)           
    avg_salary = Column(Integer, nullable=True)
    demand_level = Column(String)     
    job_keywords = Column(JSON)
    sample_jobs = Column(JSON)  
    recommended_courses = Column(JSON)         
    mentors = relationship(
        "MentorProfile",
        secondary=mentor_career_path,
        back_populates="career_paths"
    )    
    athletes = relationship(
        "AthleteProfile",
        secondary=athlete_career_path,
        back_populates="career_paths"
    )

