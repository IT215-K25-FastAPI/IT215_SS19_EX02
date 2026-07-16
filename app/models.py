from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Clinic(Base):
    """Phòng khám / Chuyên khoa - thực thể cha, quan hệ 1-N với Doctor"""
    __tablename__ = "clinics"

    id = Column(Integer, primary_key=True, index=True)
    clinic_name = Column(String(255), nullable=False)
    specialty = Column(String(255), nullable=False)

    # Quan hệ 1-N: Một phòng khám có nhiều bác sĩ
    doctors = relationship(
        "Doctor",
        back_populates="clinic",
        cascade="all, delete-orphan",
    )


class Doctor(Base):
    """Bác sĩ - thuộc 1 Clinic, sở hữu duy nhất 1 License"""
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    doctor_code = Column(String(100), nullable=False, unique=True, index=True)
    salary = Column(Float, nullable=False)
    clinic_id = Column(Integer, ForeignKey("clinics.id"), nullable=False)

    # Quan hệ N-1: Nhiều bác sĩ thuộc về 1 phòng khám
    clinic = relationship("Clinic", back_populates="doctors")

    # Quan hệ 1-1: Một bác sĩ có duy nhất 1 chứng chỉ hành nghề
    # uselist=False bắt buộc để ORM trả về 1 object đơn thay vì list
    license = relationship(
        "License",
        back_populates="doctor",
        uselist=False,
        cascade="all, delete-orphan",
    )


class License(Base):
    """Chứng chỉ hành nghề - quan hệ 1-1 với Doctor"""
    __tablename__ = "licenses"

    id = Column(Integer, primary_key=True, index=True)
    license_number = Column(String(100), nullable=False, unique=True, index=True)
    issue_by = Column(String(255), nullable=False)
    # unique=True trên FK là điều kiện bắt buộc để đảm bảo quan hệ 1-1 thực sự
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, unique=True)

    # Quan hệ 1-1: Chứng chỉ thuộc về đúng 1 bác sĩ
    doctor = relationship("Doctor", back_populates="license")
