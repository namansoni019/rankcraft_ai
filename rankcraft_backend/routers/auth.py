# routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal,get_db
from schemas.user import UserDetailsUpdate,UserRegisterInitial, UserLogin, UserOut , Token
from crud.user import create_user, authenticate_user
from core.security import create_access_token , get_password_hash , get_current_user
from models.user import User
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/auth", tags=["auth"])



# routers/auth.py

@router.post("/register")
def register(user: UserRegisterInitial, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = get_password_hash(user.password)
    new_user = User(
        name=user.name,
        email=user.email,
        hashed_password=hashed_password,
        user_code=f"temp@{user.email}"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 🔥 Token generation right after registration
    token = create_access_token(data={"sub": new_user.email})
    return {"access_token": token, "token_type": "bearer"}
    

def perform_login(db: Session, email: str):
    db_user = db.query(User).filter(User.email == email).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")

    token = create_access_token(data={"sub": db_user.email})
    return {"access_token": token, "token_type": "bearer"}

@router.put("/complete-registration")
def complete_registration(
    update_data: UserDetailsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    for key, value in update_data.dict(exclude_unset=True).items():
        setattr(current_user, key, value)

    # ✅ Update user_code based on exam_type and email
    if update_data.exam_type:
        current_user.user_code = f"{update_data.exam_type}@{current_user.email}"

    db.commit()
    db.refresh(current_user)
    return {"message": "User details updated successfully"}



@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    db_user = authenticate_user(db, form_data.username, form_data.password)
    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = create_access_token(data={"sub": db_user.email})
    return {"access_token": token, "token_type": "bearer"}