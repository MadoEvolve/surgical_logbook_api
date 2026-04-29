from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated
from sqlmodel import Session, select

from models import User, UserRead, UserCreate
from database import get_session
from schema import ApiResponse 
from werkzeug.security import generate_password_hash

router = APIRouter(prefix="/users", tags=["users"])

SessionDep = Annotated[Session, Depends(get_session)]

@router.get("/", response_model=ApiResponse[list[UserRead]])
async def read_users(session: SessionDep):
    users = session.exec(select(User)).all()
    return ApiResponse(data=users)

@router.get("/{user_id}", response_model=ApiResponse[UserRead])
async def read_user(session: SessionDep, user_id:int):
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return ApiResponse(data=user)

@router.post("/", status_code=201, response_model=ApiResponse[UserRead])
async def create_user(session: SessionDep, user:UserCreate):
    # unique registration
    exists = session.exec(select(User).where(User.registration == user.registration)).first()
    if exists:
        raise HTTPException(status_code=400, detail="Registration already exists!")
    hash_pw = generate_password_hash(user.password)
    db_user = User(username= user.username, registration=user.registration, email=user.email, hash=hash_pw)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return ApiResponse(data=db_user)

@router.put("/{user_id}", response_model=ApiResponse[UserRead])
async def update_user(session: SessionDep, user_id:int, updated: UserCreate):
    db_user = session.get(User,user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User Not Found!")
    # unique registration
    exists = session.exec(select(User).where(User.registration == updated.registration).where(User.id != user_id)).first()
    if exists:
        raise HTTPException(status_code=400, detail="User already exists!")
    hash_pw = generate_password_hash(updated.password)
    # updated version
    db_user.username = updated.username
    db_user.registration = updated.registration
    db_user.email = updated.email
    db_user.hash = hash_pw
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return ApiResponse(data=db_user)

@router.delete("/{user_id}", status_code=204)
async def delete_user(session: SessionDep,user_id: int):
    user= session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User Not Found")
    session.delete(user)
    session.commit()