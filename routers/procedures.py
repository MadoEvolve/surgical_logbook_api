from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated
from sqlmodel import Session, select

from models import Procedure, ProcedureCreate, ProcedureRead
from database import get_session
from schema import ApiResponse 

router = APIRouter(prefix="/procedures", tags=["Procedures"])

SessionDep = Annotated[Session, Depends(get_session)]

@router.get("/", response_model=ApiResponse[list[ProcedureRead]])
async def read_procedures(session: SessionDep):
    procedures = session.exec(select(Procedure)).all()
    return ApiResponse(data=procedures)

@router.get("/{procedure_id}", response_model=ApiResponse[ProcedureRead])
async def read_procedure(procedure_id: int, session: SessionDep):
    procedure = session.get(Procedure, procedure_id)
    if not procedure:
        raise HTTPException(status_code=404, detail="Procedure Not Found")
    return ApiResponse(data=procedure)

@router.post("/", status_code=201, response_model=ApiResponse[ProcedureRead])
async def create_procedure(procedure: ProcedureCreate, session: SessionDep):
    # unique
    exists = session.exec(select(Procedure).where(Procedure.name == procedure.name)).first()

    if exists:
        raise HTTPException(status_code=400, detail="Procedure already exists!")
    new_procedure = Procedure.model_validate(procedure)
    session.add(new_procedure)
    session.commit()
    session.refresh(new_procedure)
    return ApiResponse(data=new_procedure)

@router.put("/{procedure_id}", response_model=ApiResponse[ProcedureRead])
async def update_procedure(procedure_id: int, updated: ProcedureCreate, session: SessionDep):

    db_procedure = session.get(Procedure, procedure_id)

    if not db_procedure:
        raise HTTPException(status_code=404, detail="Procedure Not Found!")
    # unique
     # exclude the current record
    exists = session.exec(select(Procedure).where(Procedure.name == updated.name).where(Procedure.id != procedure_id)).first()

    if exists:
        raise HTTPException(status_code=400, detail="Procedure name already exists")

    db_procedure.name = updated.name
    db_procedure.specialty = updated.specialty
    
    session.add(db_procedure)
    session.commit()
    session.refresh(db_procedure)

    return ApiResponse(data=db_procedure)

@router.delete("/{procedure_id}", status_code=204)
async def delete_procedure(procedure_id: int, session: SessionDep):
    procedure = session.get(Procedure, procedure_id)
    if not procedure:
        raise HTTPException(status_code=404, detail="Procedure Not Found")
    session.delete(procedure)
    session.commit()