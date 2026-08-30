"""
Patient ORM model — matches the demographic data model from the assessment PDF.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Date
from .database import Base


def gen_uuid():
    return str(uuid.uuid4())


def utcnow():
    return datetime.now(timezone.utc)


class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(String, primary_key=True, default=gen_uuid)

    # Required
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    sex = Column(String(20), nullable=False)  # Male, Female, Other, Decline to Answer
    phone_number = Column(String(10), nullable=False)
    address_line_1 = Column(String, nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(2), nullable=False)
    zip_code = Column(String(10), nullable=False)  # 5-digit or ZIP+4

    # Optional
    email = Column(String, nullable=True)
    address_line_2 = Column(String, nullable=True)
    insurance_provider = Column(String, nullable=True)
    insurance_member_id = Column(String, nullable=True)
    preferred_language = Column(String, default="English", nullable=True)
    emergency_contact_name = Column(String, nullable=True)
    emergency_contact_phone = Column(String(10), nullable=True)
    transcript = Column(String, nullable=True)  # full call transcript, linked post-call by phone
    vapi_call_id = Column(String, nullable=True)  # Vapi's call ID, used to match transcript for both phone and web calls

    # Auto
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)  # soft delete