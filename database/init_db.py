import sys
from database.config import engine, Base
from database.models import Applicant, LoanApplication, CreditHistory, DecisionLog

def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

def seed_sample_data():
    from database.config import SessionLocal

    db = SessionLocal()

    applicants_data = [
        {
            "applicant_id": "APP001",
            "age": 35,
            "income": 75000.0,
            "employment_type": "Employed",
            "credit_score": 750
        },
        {
            "applicant_id": "APP002",
            "age": 28,
            "income": 55000.0,
            "employment_type": "Employed",
            "credit_score": 680
        },
        {
            "applicant_id": "APP003",
            "age": 45,
            "income": 120000.0,
            "employment_type": "Self-Employed",
            "credit_score": 720
        }
    ]

    credit_history_data = [
        {
            "applicant_id": "APP001",
            "credit_score": 750,
            "payment_history": "EXCELLENT",
            "number_of_inquiries": 2,
            "defaulted_loans": 0
        },
        {
            "applicant_id": "APP002",
            "credit_score": 680,
            "payment_history": "FAIR",
            "number_of_inquiries": 5,
            "defaulted_loans": 0
        },
        {
            "applicant_id": "APP003",
            "credit_score": 720,
            "payment_history": "GOOD",
            "number_of_inquiries": 1,
            "defaulted_loans": 0
        }
    ]

    for app_data in applicants_data:
        existing = db.query(Applicant).filter_by(applicant_id=app_data["applicant_id"]).first()
        if not existing:
            applicant = Applicant(**app_data)
            db.add(applicant)

    for ch_data in credit_history_data:
        existing = db.query(CreditHistory).filter_by(applicant_id=ch_data["applicant_id"]).first()
        if not existing:
            credit_history = CreditHistory(**ch_data)
            db.add(credit_history)

    db.commit()
    print("Sample data seeded successfully!")
    db.close()

if __name__ == "__main__":
    init_db()
    if len(sys.argv) > 1 and sys.argv[1] == "--seed":
        seed_sample_data()
