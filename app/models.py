from datetime import date
from typing import Optional

from sqlalchemy import String,Text
from sqlalchemy.orm import Mapped,mapped_column

from app.db import Base

class Problem(Base):
    __tablename__ = "problems"
    id:Mapped[int] = mapped_column(primary_key=True)
    platform: Mapped[str] = mapped_column(String(50))
    title:Mapped[str]=mapped_column(String(200))
    topic:Mapped[str]=mapped_column(String(50))
    difficulty:Mapped[str]=mapped_column(String(20))
    status:Mapped[str]=mapped_column(
        String(20),default="solved"
    )
    minutes_taken:Mapped[Optional[int]]
    solved_on:Mapped[date]=mapped_column(
        default=date.today
    )
    notes:Mapped[Optional[str]]=mapped_column(Text)
    