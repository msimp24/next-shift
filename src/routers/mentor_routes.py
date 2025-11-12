from fastapi import HTTPException, Depends, Request, Response, APIRouter
import src.db.models as models
from src.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.utils.dependencies import get_current_user
from typing import Optional, List


models.Base.metadata.create_all(bind=engine)

class Mentor(BaseModel):
    first_name:str
    last_name:str
    degree:list
    job_history:list
    current_career:str
    location:str
    age:int
    skills:list
    bio:str
    expertise:str
    
class MentorUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    degree: Optional[List[str]] = None
    job_history: Optional[List[str]] = None
    current_career: Optional[str] = None
    location: Optional[str] = None
    age: Optional[int] = None
    skills:Optional[List[str]] = None
    bio:Optional[str] = None
    expertise:Optional[str] = None

def get_db():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()  
    
    
router = APIRouter(
    prefix="/mentor",
    tags=["Mentors"],
    dependencies=[Depends(get_current_user)],
    responses={404: {"description": "Not found"}},
)    

@router.post('/create-new-mentor', status_code=201)
async def create_mentor(mentor: Mentor, req: Request, db: Session = Depends(get_db)):
    user_id = req.state.user_id 

    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="Authenticated user not found")

    if user.role != 'mentor':
        raise HTTPException(status_code=403, detail="Only users with a mentor role can create a mentor profile")


    mentor_profile = db.query(models.MentorProfile).filter(models.MentorProfile.user_id == user_id).first()
    
    if mentor_profile:
        raise HTTPException(status_code=409, detail="Mentor profile already exists for this user")

    try:
        new_mentor_profile = models.MentorProfile(**mentor.model_dump(), user_id=user_id)

        db.add(new_mentor_profile)
        db.commit()
        db.refresh(new_mentor_profile)

        return {
            "status": "success",
            "message": "Mentor profile created successfully",
            "mentor_id": new_mentor_profile.id
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during profile creation")
    

@router.get('/get-mentor/{mentor_id}')
async def get_mentor_by_id(mentor_id: str, db: Session = Depends(get_db)):
    try:
        mentor = db.query(models.MentorProfile).filter(models.MentorProfile.id == mentor_id).one()
        
        if not mentor:
            raise HTTPException(status_code=404, detail=f"Mentor not found with that ID")
        
        return mentor
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal service error: {e}")   
    
@router.get('/get-all-mentors')
async def get_all_mentors(db:Session= Depends(get_db)):
    try:
        mentors = db.query(models.MentorProfile).all()
        
        if not mentors:
            raise HTTPException(status_code=404, detail=f"No mentors found")
        
        return mentors
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal service error: {e}")
    
@router.delete('/delete-mentor/{mentor_id}')
async def delete_mentor(mentor_id : str, db:Session = Depends(get_db)):
    try:
        mentor = db.query(models.MentorProfile).filter(models.MentorProfile.id == mentor_id).one()
        
        if not mentor:
            raise HTTPException(status_code=404, detail=f"Can't find mentor with that ID")
        
        db.delete(mentor)
        db.commit()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal service error: {e}")  

@router.put('/update-mentor/{mentor_id}')
async def update_mentor(mentor_update: MentorUpdate, mentor_id : str, db: Session=Depends(get_db)):
    try:
        mentor = db.query(models.MentorProfile).filter(models.MentorProfile.id == mentor_id).first()
        
        print(mentor_update)
        
        if not mentor:
            raise HTTPException(status_code=404, detail=f"Can't find mentor with that ID")
        
        update_data = mentor_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(mentor, key, value)
            
        db.commit()
        db.refresh(mentor)

        return {
            "status": "success",
            "message": "Profile updated successfully",
            "updated_fields": mentor,
            "profile": mentor
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal service error: {e}")    