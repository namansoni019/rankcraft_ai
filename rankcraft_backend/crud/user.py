from sqlalchemy.orm import Session
from models.user import User
from schemas.user import UserCreate
from core.security import get_password_hash, verify_password

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, user: UserCreate):
    db_user = User(
        name=user.name,
        email=user.email,
        mobile=user.mobile,
        hashed_password=get_password_hash(user.password),
        user_class=user.user_class,
        exam_type=user.exam_type,
        exam_subtype=user.exam_subtype,
        target_rank=user.target_rank,
        expected_exam_date=user.expected_exam_date,
        user_code = f"{user.exam_type}@{user.email}".lower().strip(),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return False
    return user