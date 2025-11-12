from fastapi import FastAPI, Request, Depends
from src.routers import auth_routes, athlete_routes, mentor_routes, career_path_routes

app = FastAPI()

app.include_router(auth_routes.router)
app.include_router(athlete_routes.router)
app.include_router(mentor_routes.router)
app.include_router(career_path_routes.router)

@app.middleware("http")
async def add_user_id(request: Request, call_next):
    user_id = request.cookies.get("user_id")
    request.state.user_id = user_id if user_id else None
    return await call_next(request)

@app.get('/')
async def hello_world():
  return {"message":'Hello world'}

