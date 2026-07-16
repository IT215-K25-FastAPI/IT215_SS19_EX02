from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import models
import schemas


# ================= HELPER FUNCTIONS =================
def find_clinic_by_id(db: Session, clinic_id: int):
    return db.query(models.Clinic).filter(models.Clinic.id == clinic_id).first()


def find_doctor_by_id(db: Session, doctor_id: int):
    return db.query(models.Doctor).filter(models.Doctor.id == doctor_id).first()


def find_license_by_id(db: Session, license_id: int):
    return db.query(models.License).filter(models.License.id == license_id).first()


def doctor_code_exists(db: Session, doctor_code: str, exclude_id: int = None) -> bool:
    query = db.query(models.Doctor).filter(models.Doctor.doctor_code == doctor_code)
    if exclude_id is not None:
        query = query.filter(models.Doctor.id != exclude_id)
    return query.first() is not None


# ================= CLINIC SERVICE =================
def create_clinic(db: Session, clinic_data: schemas.ClinicCreate) -> models.Clinic:
    try:
        new_clinic = models.Clinic(**clinic_data.model_dump())
        db.add(new_clinic)
        db.commit()
        db.refresh(new_clinic)
        return new_clinic
    except SQLAlchemyError:
        db.rollback()
        raise


def get_clinic_detail(db: Session, clinic_id: int):
    # ORM tự động lồng ghép danh sách doctors thông qua relationship, không cần query lặp
    return find_clinic_by_id(db, clinic_id)


# ================= DOCTOR SERVICE =================
def update_doctor(db: Session, doctor_id: int, update_data: schemas.DoctorUpdate):
    doctor = find_doctor_by_id(db, doctor_id)
    if not doctor:
        return None

    update_fields = update_data.model_dump(exclude_unset=True)

    # Validate nghiệp vụ TRƯỚC khi ghi dữ liệu (không cần rollback vì chưa commit gì)
    if "doctor_code" in update_fields:
        if doctor_code_exists(db, update_fields["doctor_code"], exclude_id=doctor_id):
            raise ValueError("DUPLICATE_DOCTOR_CODE")

    if "clinic_id" in update_fields:
        if not find_clinic_by_id(db, update_fields["clinic_id"]):
            raise ValueError("CLINIC_NOT_FOUND")

    try:
        for key, value in update_fields.items():
            setattr(doctor, key, value)

        db.commit()
        db.refresh(doctor)
        return doctor
    except SQLAlchemyError:
        db.rollback()
        raise


# ================= LICENSE SERVICE =================
def delete_license(db: Session, license_id: int):
    license_obj = find_license_by_id(db, license_id)
    if not license_obj:
        return None

    try:
        db.delete(license_obj)
        db.commit()
        return license_obj
    except SQLAlchemyError:
        db.rollback()
        raise
