from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    message: Optional[str] = None


class ErrorResponse(BaseModel):
    success: bool = False
    errorCode: str
    message: str


def ok(data: Any = None, message: Optional[str] = None) -> dict[str, Any]:
    return {
        "success": True,
        "data": data,
        "message": message,
    }
