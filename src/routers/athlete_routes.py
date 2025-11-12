from fastapi import HTTPException, Depends, Request, Response, APIRouter
import src.db.models as models
from src.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.utils.dependencies import get_current_user
from typing import Optional, List


class Degree(BaseModel):
    degree: str
    institution: str
    year: Optional[int] = None  

class Profile(BaseModel):
  sport:str
  age:int
  degrees:List[Degree]
  interests:list
  years_pro:int
  bio:str
  certifications:Optional[List[str]] = None
  current_location:str
  desired_location:list
  soft_skills: list
  hard_skills: list
  
class ProfileUpdate(BaseModel):
    sport: Optional[str] = None
    age: Optional[int] = None
    degrees: Optional[Degree] = None
    interests: Optional[List[str]] = None
    years_pro: Optional[int] = None
    bio: Optional[str] = None
    certifications: Optional[List[str]] = None
    curent_location:Optional[str] = None
    desired_location:Optional[List[str]] = None
    soft_skills: Optional[List[str]] = []
    hard_skills: Optional[List[str]] = []
    
def get_db():
  try:
    db = SessionLocal()
    yield db
  finally:
    db.close()  
      
  

router = APIRouter(
    prefix="/athlete",
    tags=["Athletes"],
    dependencies=[Depends(get_current_user)],
    responses={404: {"description": "Not found"}},
)
  
@router.post('/create-profile')
async def create_profile(profile : Profile, request:Request, db: Session = Depends(get_db)):
  try:
    user_id = request.state.user_id
    athlete_profile = db.query(models.AthleteProfile).filter(models.AthleteProfile.user_id == user_id).first()
    user_profile = db.query(models.User).filter(models.User.id == user_id).first()
          
    if athlete_profile:
      raise HTTPException(status_code=409, detail=f"User already has a profile linked to their account")
    
    if user_profile.role != 'athlete':
      raise HTTPException(status_code=409, detail=f"User role needs to be an athlete")
    
    athlete_profile = models.AthleteProfile(**profile.model_dump(), user_id=user_id)
    
    
    db.add(athlete_profile)
    db.commit()
    db.refresh(athlete_profile)
    
    models.User
    
    
    return {"status":'success', 'message':'Athlete profile successfully created'}
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Internal service error: {e}")  
  
  
@router.put('/update-profile/{athlete_id}')
async def update_player_profile(profile: ProfileUpdate, athlete_id:str,request : Request, db : Session = Depends(get_db)): 
    try:
      user_profile = db.query(models.AthleteProfile).filter(models.AthleteProfile.id == athlete_id).first()
        
      if not user_profile:
        raise HTTPException(status_code=404, detail=f"Can't find the profile you are looking to update")
      
      update_data = profile.model_dump(exclude_unset=True)
      for key, value in update_data.items():
          setattr(user_profile, key, value)

      db.commit()
      db.refresh(user_profile)

      return {
            "status": "success",
            "message": "Profile updated successfully",
            "updated_fields": update_data,
            "profile": user_profile
        }
  
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Internal service error: {e}")
  
  
@router.get('/get-athlete-profile/{athlete_id}')
async def get_athlete_profile(req : Request, athlete_id : str, db : Session = Depends(get_db)):
    try:
      
      player_profile = db.query(models.AthleteProfile).filter(models.AthleteProfile.id == athlete_id).first()
      
      if not player_profile:
        raise HTTPException(status_code=404, detail=f"Player not found with id: {athlete_id}")
      
      return player_profile
      
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Internal service error: {e}")  
    
    
@router.delete('/delete-athlete-profile/{athlete_id}')
async def delete_athlete_profile(req : Request, athlete_id :str , db : Session = Depends(get_db)):
  try:
    
    player_profile = db.query(models.AthleteProfile).filter(models.AthleteProfile.id == athlete_id).one()
    
    if not player_profile:
      raise HTTPException(status_code=404, detail=f"Can't find user with id {athlete_id}")
    
    db.delete(player_profile)
    db.commit()
    
    return {
      "message": f"Player profile with id {athlete_id} succcesfully deleted"
    }
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Internal Service error: {e}")      
  
  
@router.get('/all-athletes')
async def get_all_athletes(db : Session = Depends(get_db)):
  try:
    
    athletes = db.query(models.AthleteProfile).all()
    
    if not athletes:
      raise HTTPException(status_code=404, detail=f"No athletes found")
    
    return athletes
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Internal service error: {e}")
  
