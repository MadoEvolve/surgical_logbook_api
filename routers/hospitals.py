from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated
from sqlmodel import Session, select

from models import Hospital, HospitalRead, HospitalCreate
from database import get_session
from schema import ApiResponse 

router = APIRouter(prefix="/hospitals", tags=["hospitals"])

SessionDep = Annotated[Session, Depends(get_session)]

@router.get("/", response_model=ApiResponse[list[HospitalRead]])
async def read_hospitals(session: SessionDep):
    hospitals = session.exec(select(Hospital)).all()
    return ApiResponse(data=hospitals)

@router.get("/{hospital_id}", response_model=ApiResponse[HospitalRead])
async def read_hospital(session: SessionDep, hospital_id: int):
    hospital = session.get(Hospital, hospital_id)

    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")
    return ApiResponse(data=hospital)

@router.post("/", status_code=201, response_model=ApiResponse[HospitalRead])
async def create_hospital(session:SessionDep, hospital: HospitalCreate):
    # unique
    exists = session.exec(select(Hospital).where(Hospital.name == hospital.name)).first()
    if exists:
        raise HTTPException(status_code=400, detail="Hospital already exists!")
    
    db_hospital = Hospital.model_validate(hospital)
    session.add(db_hospital)
    session.commit()
    session.refresh(db_hospital)
    return ApiResponse(data=db_hospital)

@router.put("/{hospital_id}", response_model=ApiResponse[HospitalRead])
async def update_hospital(session: SessionDep, hospital_id: int, updated: HospitalCreate):
    db_hospital = session.get(Hospital, hospital_id)
    if not db_hospital:
        raise HTTPException(status_code=404, detail="Hospital Not Found!")
    
    # unique update
    exists = session.exec(select(Hospital).where(Hospital.name == updated.name).where(Hospital.id != hospital_id)).first()
    if exists:
        raise HTTPException(status_code=400, detail="Hospital already exists!")
    
    db_hospital.name = updated.name
    db_hospital.location = updated.location
    session.add(db_hospital)
    session.commit()
    session.refresh(db_hospital)
    return ApiResponse(data=db_hospital)

@router.delete("/{hospital_id}", status_code=204)
async def delete_hospital(session: SessionDep,hospital_id: int):
    hospital = session.get(Hospital, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital Not Found")
    session.delete(hospital)
    session.commit()
    
