from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


# ================= CLINIC =================
class ClinicCreate(BaseModel):
    clinic_name: str = Field(..., min_length=1)
    specialty: str = Field(..., min_length=1)


class DoctorInClinicResponse(BaseModel):
    """Schema rút gọn của Doctor, dùng để lồng vào ClinicDetailResponse"""
    id: int
    doctor_code: str
    salary: float

    class Config:
        from_attributes = True


class ClinicDetailResponse(BaseModel):
    id: int
    clinic_name: str
    specialty: str
    doctors: List[DoctorInClinicResponse] = []

    class Config:
        from_attributes = True


# ================= DOCTOR =================
class DoctorUpdate(BaseModel):
    """Cho phép cập nhật động (PATCH) - mọi field đều optional"""
    doctor_code: Optional[str] = Field(None, min_length=1)
    salary: Optional[float] = None
    clinic_id: Optional[int] = None


class DoctorResponse(BaseModel):
    id: int
    doctor_code: str
    salary: float
    clinic_id: int

    class Config:
        from_attributes = True


# ================= LICENSE =================
class LicenseResponse(BaseModel):
    id: int
    license_number: str
    issue_by: str
    doctor_id: int

    class Config:
        from_attributes = True


# ================= UNIFIED ENVELOPE (6 trường) =================
class ResponseEnvelope(BaseModel):
    """
    Cấu trúc phản hồi thống nhất cho toàn bộ API:
    success, status_code, message, data, timestamp, path
    """
    success: bool
    status_code: int
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    path: Optional[str] = None
