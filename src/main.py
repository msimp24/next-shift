from fastapi import FastAPI, HTTPException


app = FastAPI()


@app.get('/')
async def hello_world():
  return {"message":'Hello world'}