import json
import os
from fastmcp.server import FastMCP
from fastmcp.utilities.subprocess import subprocess_server
from database.config import SessionLocal
from database.models import Applicant, CreditHistory

app = FastMCP("applicant-db")

@app.tool()
def get_applicant_profile(applicant_id: str) -> dict:
    db = SessionLocal()
    try:
        applicant = db.query(Applicant).filter_by(applicant_id=applicant_id).first()
        if not applicant:
            return {"error": f"Applicant {applicant_id} not found"}

        income_stability_score = calculate_income_stability(applicant.employment_type, applicant.income)
        employment_risk = calculate_employment_risk(applicant.employment_type)

        return {
            "applicant_id": applicant.applicant_id,
            "age": applicant.age,
            "income": applicant.income,
            "employment_type": applicant.employment_type,
            "credit_score": applicant.credit_score,
            "income_stability_score": income_stability_score,
            "employment_risk": employment_risk
        }
    finally:
        db.close()

@app.tool()
def get_credit_history(applicant_id: str) -> dict:
    db = SessionLocal()
    try:
        credit_history = db.query(CreditHistory).filter_by(applicant_id=applicant_id).first()
        if not credit_history:
            return {"error": f"Credit history for {applicant_id} not found"}

        return {
            "applicant_id": credit_history.applicant_id,
            "credit_score": credit_history.credit_score,
            "payment_history": credit_history.payment_history,
            "number_of_inquiries": credit_history.number_of_inquiries,
            "defaulted_loans": credit_history.defaulted_loans,
            "payment_history_risk": get_payment_history_risk(credit_history.payment_history)
        }
    finally:
        db.close()

@app.tool()
def validate_application_completeness(applicant_id: str, loan_amount: float,
                                      tenure_months: int, existing_liabilities: float) -> dict:
    completeness_flags = {
        "has_applicant": bool(applicant_id),
        "has_loan_amount": loan_amount > 0,
        "has_tenure": tenure_months > 0,
        "has_liabilities": existing_liabilities >= 0,
        "is_complete": all([
            bool(applicant_id),
            loan_amount > 0,
            tenure_months > 0,
            existing_liabilities >= 0
        ])
    }
    return completeness_flags

def calculate_income_stability(employment_type: str, income: float) -> float:
    stability_scores = {
        "Employed": 0.85,
        "Self-Employed": 0.65,
        "Freelancer": 0.55,
        "Unemployed": 0.0,
        "Retired": 0.70
    }
    return stability_scores.get(employment_type, 0.5)

def calculate_employment_risk(employment_type: str) -> str:
    risk_levels = {
        "Employed": "LOW",
        "Self-Employed": "MEDIUM",
        "Freelancer": "HIGH",
        "Unemployed": "VERY_HIGH",
        "Retired": "MEDIUM"
    }
    return risk_levels.get(employment_type, "UNKNOWN")

def get_payment_history_risk(payment_history: str) -> str:
    risk_map = {
        "EXCELLENT": "VERY_LOW",
        "GOOD": "LOW",
        "FAIR": "MEDIUM",
        "POOR": "HIGH"
    }
    return risk_map.get(payment_history, "UNKNOWN")

if __name__ == "__main__":
    port = int(os.getenv("APPLICANT_DB_PORT", 8001))
    print(f"Starting Applicant DB MCP Server on port {port}")
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
