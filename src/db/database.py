from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()

ENV_DB_PATH = os.getenv('DB_PATH')

DB_PATH = Path(__file__).resolve().parent.parent.parent

DB_FILE_PATH = DB_PATH / 'data' / 'database.db'

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_FILE_PATH}" 

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread":False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


  
