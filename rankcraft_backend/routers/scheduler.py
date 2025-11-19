from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas.scheduler import ScheduleRequest, ReScheduleRequest
from database import get_db
from ai.scheduler import generate_schedule_with_llama
from models.schedule_plan import SchedulePlan
from core.security import get_current_user
from models.user import User
import json
from datetime import date

router = APIRouter()

# ----------------- Generate Schedule -------------------
@router.post("/generate-schedule")
def generate_schedule(
    request: ScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Check if schedule already exists
    existing = db.query(SchedulePlan).filter(SchedulePlan.user_id == current_user.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Schedule already exists.")

    # Validate user profile
    if not current_user.exam_type or not current_user.expected_exam_date:
        raise HTTPException(status_code=400, detail="User profile incomplete.")

    # Prompt input
    ai_input = {
        "exam_name": current_user.exam_type,
        "exam_date": str(current_user.expected_exam_date),
        "completed_topics": request.completed_topics,
        "start_date": str(date.today()), 
        "daily_study_hours": request.daily_study_hours,
        
    }

    # Call LLaMA
    ai_response = generate_schedule_with_llama(ai_input)

    # Parse AI response JSON
    try:
        ai_response_json = json.loads(ai_response)
    except:
        ai_response_json = {"raw": ai_response}

# ✅ Extract covered topics from LLM-generated schedule
    covered_topics = []
    chunks = ai_response_json.get("schedule", {}).get("chunks", [])

    for chunk in chunks:
        for day in chunk.get("days", []):
            for task in day.get("tasks", []):
                if task["type"] in ["study", "revision"]:
                    topic_str = f"{task['subject']}: {task['topic']}"
                if topic_str not in covered_topics:
                    covered_topics.append(topic_str)
    # Save to DB
    schedule = SchedulePlan(
    user_id=current_user.id,
    exam_name=current_user.exam_type,
    exam_date=current_user.expected_exam_date,
    completed_topics=", ".join(request.completed_topics),
    covered_topics=", ".join(covered_topics),
    schedule_json=ai_response_json,
)

    db.add(schedule)
    db.commit()
    db.refresh(schedule)

    return {
        "message": "Schedule created using LLaMA and saved.",
        "schedule": ai_response_json
    }

# ----------------- Get Schedule -------------------
@router.get("/my-schedule")
def get_schedule(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    schedule = db.query(SchedulePlan).filter(SchedulePlan.user_id == current_user.id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="No schedule found for this user")
    return {"schedule": schedule.schedule_json}

# ----------------- Re-Generate Schedule -------------------
@router.post("/re-generate")
def regenerate_schedule(
    payload: ReScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # fetch the latest existing schedule
    previous_schedule = db.query(SchedulePlan).filter(SchedulePlan.user_id == current_user.id).first()

    if not previous_schedule:
        raise HTTPException(status_code=404, detail="No previous schedule found.")

    ai_input = {
    "exam_name": current_user.exam_type,
    "exam_date": current_user.expected_exam_date.isoformat(),
    "daily_study_hours": payload.daily_study_hours,
    "start_date": str(date.today()),  # new 30-day chunk starts from today
    "completed_topics": previous_schedule.covered_topics or [],
    "backlog_topics": payload.backlog_topics,
}

    ai_response = generate_schedule_with_llama(ai_input)

    # Parse AI response JSON
    try:
        ai_response_json = json.loads(ai_response)
    except:
        ai_response_json = {"raw": ai_response}

# ✅ Extract covered topics from LLM-generated schedule
    covered_topics = []
    chunks = ai_response_json.get("schedule", {}).get("chunks", [])

    for chunk in chunks:
        for day in chunk.get("days", []):
            for task in day.get("tasks", []):
                if task["type"] in ["study", "revision"]:
                    topic_str = f"{task['subject']}: {task['topic']}"
                if topic_str not in covered_topics:
                    covered_topics.append(topic_str)
    # Update or insert
    existing = db.query(SchedulePlan).filter(SchedulePlan.user_id == current_user.id).first()
    if existing:
        existing.schedule_json = ai_response_json
    else:
        schedule = SchedulePlan(
        user_id=current_user.id,
        exam_name=current_user.exam_type,
        exam_date=current_user.expected_exam_date,
        completed_topics=", ".join(payload.completed_topics),
        covered_topics=", ".join(covered_topics),
        schedule_json=ai_response_json,
    )
        db.add(schedule)

    db.commit()

    return {"message": "Schedule re-generated", "schedule": ai_response_json}