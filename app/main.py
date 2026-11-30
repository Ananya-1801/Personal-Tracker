from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import Base, engine, get_db


Base.metadata.create_all(bind=engine)
app = FastAPI(title="Practice Tracker")

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/about")
def about():
    return {
        "project": "Personal Tracker",
        "version": 1,
        "purpose": "Track coding practice"
    }

@app.get("/problems/{problem_id}")
def get_problem(problem_id:int):
    return {"requested_problem":problem_id}

@app.get("/search")
def search(topic:str,difficulty:str="easy"):
    return{
        "topic":topic,
        "difficulty":difficulty
    }

@app.get("/db-check")
def check_database(db: Session = Depends(get_db)):
    result = db.execute(
        text("SELECT current_database()")
    )

    return{
        "status":"connected",
        "database":result.scalar()
    }