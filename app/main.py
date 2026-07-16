from datetime import datetime

from fastapi import Depends, FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import models
import schemas
import service
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Medical Management API")


def build_envelope(success: bool, status_code: int, message: str, data=None, path: str = ""):
    return {
        "success": success,
        "status_code": status_code,
        "message": message,
        "data": data,
        "timestamp": datetime.now().isoformat(),
        "path": path,
    }


# ================= GLOBAL EXCEPTION HANDLERS (OWASP A05) =================
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    # Không lộ chi tiết lỗi hệ thống/DB ra ngoài (OWASP A05 - Security Misconfiguration)
    return JSONResponse(
        status_code=500,
        content=build_envelope(
            False, 500, "Lỗi hệ thống cơ sở dữ liệu. Vui lòng thử lại sau.",
            path=str(request.url.path),
        ),
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    error_map = {
        "DUPLICATE_DOCTOR_CODE": (409, "Mã bác sĩ (doctor_code) đã tồn tại trong hệ thống."),
        "CLINIC_NOT_FOUND": (404, "Phòng khám tương ứng với clinic_id không tồn tại."),
    }
    status_code, message = error_map.get(str(exc), (400, "Dữ liệu không hợp lệ."))
    return JSONResponse(
        status_code=status_code,
        content=build_envelope(False, status_code, message, path=str(request.url.path)),
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=build_envelope(
            False, 500, "Đã xảy ra lỗi không xác định trên hệ thống.",
            path=str(request.url.path),
        ),
    )


# ================= CLINIC ENDPOINTS =================
@app.post("/clinics", status_code=status.HTTP_201_CREATED)
def create_clinic(
    clinic: schemas.ClinicCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    new_clinic = service.create_clinic(db, clinic)
    result = schemas.ClinicDetailResponse.model_validate(new_clinic)
    return build_envelope(
        True, 201, "Tạo phòng khám thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )


@app.get("/clinics/{clinic_id}", status_code=status.HTTP_200_OK)
def get_clinic(clinic_id: int, request: Request, db: Session = Depends(get_db)):
    clinic = service.get_clinic_detail(db, clinic_id)
    if not clinic:
        return JSONResponse(
            status_code=404,
            content=build_envelope(
                False, 404, f"Không tìm thấy phòng khám với id = {clinic_id}.",
                path=str(request.url.path),
            ),
        )
    result = schemas.ClinicDetailResponse.model_validate(clinic)
    return build_envelope(
        True, 200, "Lấy thông tin chi tiết phòng khám thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )


# ================= DOCTOR ENDPOINTS =================
@app.patch("/doctors/{doctor_id}", status_code=status.HTTP_200_OK)
def patch_doctor(
    doctor_id: int,
    update_data: schemas.DoctorUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    doctor = service.update_doctor(db, doctor_id, update_data)
    if doctor is None:
        return JSONResponse(
            status_code=404,
            content=build_envelope(
                False, 404, f"Không tìm thấy bác sĩ với id = {doctor_id}.",
                path=str(request.url.path),
            ),
        )
    result = schemas.DoctorResponse.model_validate(doctor)
    return build_envelope(
        True, 200, "Cập nhật bác sĩ thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )


# ================= LICENSE ENDPOINTS =================
@app.delete("/licenses/{license_id}", status_code=status.HTTP_200_OK)
def delete_license(license_id: int, request: Request, db: Session = Depends(get_db)):
    deleted = service.delete_license(db, license_id)
    if deleted is None:
        return JSONResponse(
            status_code=404,
            content=build_envelope(
                False, 404, f"Không tìm thấy chứng chỉ hành nghề với id = {license_id}.",
                path=str(request.url.path),
            ),
        )
    result = schemas.LicenseResponse.model_validate(deleted)
    return build_envelope(
        True, 200, "Xóa chứng chỉ hành nghề thành công.",
        data=result.model_dump(), path=str(request.url.path),
    )
