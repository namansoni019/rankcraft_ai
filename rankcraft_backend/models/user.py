# models/user.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, func,Date
from database import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    mobile = Column(String, unique=True, nullable=True)
    hashed_password = Column(String, nullable=True)  # optional for OTP login
    user_class = Column(String, nullable=True)  # pre_11th, 11th, 12th, pass_12th
    exam_type = Column(String, nullable=True)  # jee or neet
    exam_subtype = Column(String, nullable=True)  # main or advanced (only if jee)
    target_rank = Column(Integer, nullable=True)  # Optional field
    user_code = Column(String, unique=True)  # jee@id or neet@id
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expected_exam_date = Column(Date, nullable=True)
    schedules = relationship("SchedulePlan", back_populates="user")