"""Run once to seed 2 demo patients: python seed.py"""
from app.database import SessionLocal, engine, Base
from app.models import Patient
from datetime import date

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if db.query(Patient).count() == 0:
    db.add_all([
        Patient(
            first_name="John", last_name="Smith", date_of_birth=date(1985, 3, 15),
            sex="Male", phone_number="5125550101", address_line_1="400 Congress Ave",
            city="Austin", state="TX", zip_code="78701", email="john.smith@example.com",
            preferred_language="English",
        ),
        Patient(
            first_name="Maria", last_name="Garcia", date_of_birth=date(1992, 11, 2),
            sex="Female", phone_number="3055550199", address_line_1="88 Ocean Dr",
            city="Miami", state="FL", zip_code="33139", preferred_language="Spanish",
        ),
    ])
    db.commit()
    print("Seeded 2 demo patients.")
else:
    print("Patients already exist, skipping seed.")
db.close()
