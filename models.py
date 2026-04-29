from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import field_validator
from sqlmodel import SQLModel, Field

# Base --> DB --> Create --> Read
# Procedures table
class ProcedureBase(SQLModel):
    name: str = Field(index=True, unique=True)
    specialty: str
    @field_validator("name")
    def standardize_name(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("specialty")
    def standardize_specialty(cls, v: str) -> str:
        return v.strip().title()

class Procedure(ProcedureBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    
class ProcedureCreate(ProcedureBase):
     pass

class ProcedureRead(ProcedureBase):
     id: int

#Hospitals table
class HospitalBase(SQLModel):
    name:str = Field(index=True, unique=True)
    @field_validator("name")
    def standardize_name(cls, v: str) -> str:
        return v.strip().title()
    location:str
    @field_validator("location")
    def standardize_location(cls, v: str) ->str:
        return v.strip().title()

class Hospital(HospitalBase, table=True):
     id: int | None = Field(default=None, primary_key=True)

class HospitalCreate(HospitalBase):
     pass

class HospitalRead(HospitalBase):
     id: int

#Users table
class UserBase(SQLModel):
     username:str
     registration:str = Field(index=True, unique=True)
     email:str

class User(UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    hash: str

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int

# Log table
class RoleEnum(str, Enum):
    performed = "performed"
    observed = "observed"
    assistant = "assistant"
    supervised = "supervised"
    training = "training"

class LogBase(SQLModel):
    user_id: int = Field(foreign_key="user.id")
    procedure_id: int = Field(foreign_key="procedure.id")
    hospital_id: int = Field(foreign_key="hospital.id")

    role: RoleEnum
    notes: Optional[str] = None
    procedure_date: datetime


class Log(LogBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    log_clock: datetime = Field(default_factory=datetime.now)

class LogCreate(LogBase):
     pass

class LogRead(LogBase):
    id: int
    log_clock: datetime