from fastapi import APIRouter, HTTPException, Depends, Response
import src.db.models as models
from src.db.database import engine, SessionLocal
from sqlalchemy.orm import Session
from enum import Enum
from pydantic import BaseModel, EmailStr
from src.utils.security import hash_password, verify_password


models.Base.metadata.create_all(bind=engine)

def get_db():
  try:
    db = SessionLocal()
    yield db
  finally:
    db.close()  
    
class UserRole(str, Enum):
    athlete = "athlete"
    mentor = "mentor"
    admin = "admin"
    
class UserCreate(BaseModel):
    email: EmailStr   
    first_name:str
    last_name:str
    password:str
    confirm_pass:str
    role:UserRole
    
    
router = APIRouter(
    prefix="/auth",
    tags=["Users"],
    responses={404: {"description": "Not found"}},
)

@router.post('/create-user')
async def create_user(user : UserCreate, db : Session=Depends(get_db)):
  
  try:
        
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
      
    if(user.password != user.confirm_pass):
      raise HTTPException(status_code=400, detail="Passwords do not match")  
    
    db_user = models.User(first_name=user.first_name, last_name = user.last_name, email=user.email,  hashed_password=hash_password(user.password[:72]), role=user.role.value)
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
  
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Error creating a new user: {e}")
  
  return {'status':'success', 'message':f"User with email {user.email} successfully added to the DB"}

@router.post('/login')
async def login_user(email: str, password: str, response:Response ,db:Session = Depends(get_db)):
  try:
    existing_user = db.query(models.User).filter(models.User.email == email).first()
    
    if not existing_user:
      raise HTTPException(status_code=404, detail='User not found with that email')
    
    if not verify_password(password, hashed_password=existing_user.hashed_password):
      raise HTTPException(status_code=401, detail="Incorrect password, please try again")
    
    #for mvp use only
    response.set_cookie(key="user_id", value=str(existing_user.id))
    return {"message": "Logged in"}
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Database error: {e}")
  
@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("user_id")
    return {"message": "Logged out successfully"}