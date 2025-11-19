from pydantic import BaseModel
from typing import List, Optional

class ScheduleRequest(BaseModel):
    completed_topics: List[str]
    daily_study_hours: int

class ScheduleResponse(BaseModel):
    message: str
    schedule: str



class ReScheduleRequest(BaseModel):
    completed_topics: List[str]
    backlog_topics: Optional[List[str]] = []
    daily_study_hours: int