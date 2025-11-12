from fastapi import Request, HTTPException, Depends
from src.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
import src.db.models as models


def get_db():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()  
    


def get_current_user(request: Request):
    user_id = request.state.user_id
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user_id


def attach_current_athlete(request : Request, db : Session = Depends(get_db)):
    user_id = request.state.user_id
    if not user_id:
        raise HTTPException(status_code=404, detail=f"Not authenticated")
    
    try:
        
        curr_athlete = db.query(models.AthleteProfile).filter(models.AthleteProfile == user_id).first()
        
        if not curr_athlete:
            raise HTTPException(status_code=404, detail=f"Could not find an athlete matching that user ID")
        
        athlete_id = curr_athlete.id
        return athlete_id

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error {e}")