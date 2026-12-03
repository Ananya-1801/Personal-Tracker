from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel,ConfigDict,Field

class Difficulty(str,Enum):
    easy="easy"
    medium="medium"
    hard="hard"

class Status(str,Enum):
    solved="solved"
    attempted="attempted"
    revisit="revisit"

class ProblemCreate(BaseModel):

    model_config=ConfigDict(
        use_enum_values=True,
        validate_default=True
    )

    platform:str=Field(
        min_length=1,max_length=50
    )

    title:str=Field(
        min_length=1,max_length=200
    )

    topic:str=Field(
        min_length=1,max_length=50
    )

    difficulty:Difficulty

    status: Status = Status.solved
    minutes_taken:Optional[int]=Field(
        default=None,ge=0
    )
    solved_on:Optional[date]=None
    notes:Optional[str]=None

class ProblemOut(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    platform: str
    title: str
    topic: str
    difficulty: str
    status: str

    minutes_taken: Optional[int] = None

    solved_on: date

    notes: Optional[str] = None

class ProblemUpdate(BaseModel):

    model_config = ConfigDict(
        use_enum_values=True,
        validate_default=True
    )

    platform: Optional[str] = Field(
        default=None, min_length=1, max_length=50
    )

    title: Optional[str] = Field(
        default=None, min_length=1, max_length=200
    )

    topic: Optional[str] = Field(
        default=None, min_length=1, max_length=50
    )

    difficulty: Optional[Difficulty] = None

    status: Optional[Status] = None

    minutes_taken: Optional[int] = Field(
        default=None, ge=0
    )

    solved_on: Optional[date] = None

    notes: Optional[str] = None