# app/models/valid_doctor_licenses.py
from __future__ import annotations
from typing import Optional
from sqlmodel import Field, SQLModel


class ValidDoctorLicenseBase(SQLModel):
    code: str = Field(max_length=255, primary_key=True, nullable=False, description="의사 면허 코드")
 
class ValidDoctorLicense(ValidDoctorLicenseBase, table=True):
    pass


class ValidDoctorLicenseCreate(ValidDoctorLicenseBase):
    pass


class ValidDoctorLicenseRead(ValidDoctorLicenseBase):
    class Config:
        from_attributes = True


class ValidDoctorLicenseUpdate(SQLModel):
    pass 
   