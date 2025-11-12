from fastapi import HTTPException, Depends, Request, Response, APIRouter
import src.db.models as models
from src.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.utils.dependencies import get_current_user, attach_current_athlete
from typing import Optional, List


def get_db():
  try:
    db = SessionLocal()
    yield db
  finally:
    db.close()  
    
    
router = APIRouter(
    prefix="/career",
    tags=["Careers"],
    responses={404: {"description": "Not found"}},
)  

class Career(BaseModel):
    title:str
    description:str
    required_skills:list 
    education: list         
    industries: list         
    avg_salary : Optional[float]
    demand_level:str 
    job_keywords : list
    sample_jobs : list   
    recommended_courses:list
    
     
    
class CareerUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    education: Optional[List[str]] = None
    industries: Optional[str] = None
    avg_salary: Optional[float] = None
    demand_level: Optional[str] = None
    job_keywords:Optional[List[str]] = None
    sample_jobs:Optional[List[str]] = None
    recommened_courses:Optional[List[str]] = None

@router.get('/all')
async def get_all_careers(page : int = 0, limit : int = 10, db: Session = Depends(get_db)):
  try:
    
    careers = db.query(models.CareerPath).all()
    
    if not careers:
      raise HTTPException(status_code=404, detail=f"No careers found")
    
    return careers[page * limit:(page + 1) * limit]
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Internal Service error: {e}")            
    
    
@router.post('/create-career')
async def create_career_path(career : Career, db : Session = Depends(get_db)):
  try:
    print(career.title)
    new_career = db.query(models.CareerPath).filter(models.CareerPath.title == career.title).first()
    
    if new_career:
      raise HTTPException(status_code=409, detail=f"Already a career path with that title")
        
    new_career = models.CareerPath(**career.model_dump())
    
    db.add(new_career)
    db.commit()
    db.refresh(new_career)
    
    return {"status":'success',
            "message": "Career path created successfully",
            "career_id": new_career.id
            }
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Internal service error: {e}")    

@router.get('/{career_id}')
async def get_career_by_id(career_id: str, req : Request, db : Session = Depends(get_db)):
  try: 
    career = db.query(models.CareerPath).filter(models.CareerPath.id == career_id).first()
    
    if not career:
      raise HTTPException(status_code=404, detail=f"Could not find Career path with that ID")
    
    return career
    
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Internal server error: {e}")  
  
  
@router.put('/{career_id}')
async def update_career_path(career_update : CareerUpdate, career_id : str,db: Session=Depends(get_db)):
    try:
      
      career = db.query(models.CareerPath).filter(models.CareerPath.id == career_id).first()
      
      if not career:
        raise HTTPException(status_code=404, detail=f"Can't find career with that ID")
      
      
      update_data = career_update.model_dump(exclude_unset=True)
      for key, value in update_data.items():
          setattr(career, key, value)
        
      db.commit()
      db.refresh(career)
      
      return {
            "status": "success",
            "message": "Career updated successfully",
            "career": career
            }
      
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Internal Service error: {e}")  
    

@router.delete('/{career_id}')
async def delete_career_path(career_id : str, db: Session=Depends(get_db)):
    try:
      
      career = db.query(models.CareerPath).filter(models.CareerPath.id == career_id).first()
      
      if not career:
        raise HTTPException(status_code=404, detail=f"Can't find career with that ID")
      
      db.delete(career)
      db.commit()

      return {
        'status': 'Success',
        "message":f"Career path with ID {career_id} was successfully deleted"
      }
      
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Internal Service error: {e}")  
        
        
