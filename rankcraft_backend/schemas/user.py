from pydantic import BaseModel, EmailStr
from typing import Optional, Literal
from datetime import date

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    mobile: str
    password: Optional[str] = None
    user_class: Literal["11th", "12th", "12th_pass"]
    target_rank: Optional[int] = None
    exam_type: Literal["jee", "neet"]
    exam_subtype: Optional[Literal["main", "advanced"]] = None
    expected_exam_date: Optional[date] = None

class UserRegisterInitial(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserDetailsUpdate(BaseModel):
    mobile: Optional[str] = None
    user_class: Optional[str] = None
    exam_type: Optional[str] = None
    exam_subtype: Optional[str] = None
    target_rank: Optional[str] = None
    expected_exam_date: Optional[date] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str