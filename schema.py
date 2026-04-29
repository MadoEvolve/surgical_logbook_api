from pydantic import BaseModel
from typing import Generic, TypeVar

# creating a template response for API
T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    data: T