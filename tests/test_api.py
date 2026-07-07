import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from api.main import app
from database.config import SessionLocal
from database.models import Applicant, CreditHistory

client = TestClient(app)

@pytest.fixture
def setup_test_data():
    db = SessionLocal()
    applicant = Applicant(
        applicant_id="TEST001",
        age=35,
        income=75000,
        employment_type="Employed",
        credit_score=750
    )
    credit = CreditHistory(
        applicant_id="TEST001",
        credit_score=750,
        payment_history="EXCELLENT"
    )
    db.add(applicant)
    db.add(credit)
    db.commit()
    db.close()
    yield
    db = SessionLocal()
    db.query(Applicant).filter_by(applicant_id="TEST001").delete()
    db.query(CreditHistory).filter_by(applicant_id="TEST001").delete()
    db.commit()
    db.close()

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]

def test_submit_loan_application(setup_test_data):
    payload = {
        "applicant_id": "TEST001",
        "age": 35,
        "income": 75000,
        "employment_type": "Employed",
        "credit_score": 750,
        "loan_amount": 200000,
        "tenure_months": 60,
        "existing_liabilities": 50000,
        "location": "Metropolitan"
    }

    response = client.post("/api/applications/submit", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "application_id" in data
    assert data["applicant_id"] == "TEST001"
    assert data["decision"] in ["APPROVED", "REJECTED", "REVIEW"]
    assert data["risk_score"] >= 0
    assert data["confidence_level"] >= 0

def test_get_application_status(setup_test_data):
    payload = {
        "applicant_id": "TEST001",
        "age": 35,
        "income": 75000,
        "employment_type": "Employed",
        "credit_score": 750,
        "loan_amount": 200000,
        "tenure_months": 60,
        "existing_liabilities": 50000,
        "location": "Metropolitan"
    }

    submit_response = client.post("/api/applications/submit", json=payload)
    application_id = submit_response.json()["application_id"]

    response = client.get(f"/api/applications/{application_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["application_id"] == application_id
    assert data["applicant_id"] == "TEST001"
    assert data["status"] in ["APPROVED", "REJECTED", "REVIEW", "PENDING"]

def test_invalid_application():
    payload = {
        "applicant_id": "",
        "age": 25,
        "income": -5000,
        "employment_type": "Employed",
        "credit_score": 750,
        "loan_amount": 0,
        "tenure_months": 0,
        "existing_liabilities": 0,
        "location": "Metropolitan"
    }

    response = client.post("/api/applications/submit", json=payload)
    assert response.status_code == 422

def test_list_applications():
    response = client.get("/api/applications?skip=0&limit=10")
    assert response.status_code == 200

    data = response.json()
    assert "total" in data
    assert "applications" in data
    assert isinstance(data["applications"], list)
