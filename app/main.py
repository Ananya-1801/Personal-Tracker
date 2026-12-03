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

@app.get("/db-check")
def check_database(db: Session = Depends(get_db)):
    result = db.execute(
        text("SELECT current_database()")
    )

    return{
        "status":"connected",
        "database":result.scalar()
    }

@app.post(
    "/problems",
    response_model=schemas.ProblemOut,
    status_code=201
)
def create_problem(
    payload: schemas.ProblemCreate,
    db: Session = Depends(get_db)
):

    problem = models.Problem(
        **payload.model_dump(exclude_none=True)
    )

    db.add(problem)
    db.commit()
    db.refresh(problem)

    return problem

@app.get("/problems",response_model=List[schemas.ProblemOut])
def list_problems(db:Session=Depends(get_db)):
    return db.scalars(
        select(models.Problem)
        .order_by(models.Problem.id)
    ).all()

@app.get("/problems/{problem_id}",response_model=schemas.ProblemOut)
def get_problem(
    problem_id:int,
    db:Session=Depends(get_db)
):
    problem = db.get(models.Problem,problem_id)

    if problem is None:
        raise HTTPException(
            status_code=404,
            detail = "Problem not found"
        )
    return problem

@app.patch("/problems/{problem_id}",response_model=schemas.ProblemOut)
def update_problem(
    problem_id:int,
    payload:schemas.ProblemUpdate,
    db:Session = Depends(get_db)
):
    problem = db.get(models.Problem,problem_id)

    if problem is None:
        raise HTTPException(
            status_code = 404,
            detail = "Problem not found"
        )
    changes = payload.model_dump(exclude_unset=True)

    required_fields={
        "platform","title","topic",
        "difficulty","status","solved_on"
    }

    for field,value in changes.items():
        if field in required_fields and value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )
        setattr(problem,field,value)
    db.commit()
    db.refresh(problem)

    return problem

@app.delete("/problems/problem{id}",status_code=204)
def delete_problem(
    problem_id:int,
    db: Session = Depends(get_db)
):
    problem = db.get(models.Problem,problem_id)
    if problem is None:
        raise HTTPException(
            status_code=404,
            detail="Problem not found"
        )
    db.delete(problem)
    db.commit()

