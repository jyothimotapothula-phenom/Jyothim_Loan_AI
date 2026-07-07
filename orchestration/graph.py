import os
import uuid
from typing import TypedDict
from datetime import datetime
import anthropic
from langgraph.graph import StateGraph, END
from database.config import SessionLocal
from database.models import LoanApplication, ApplicationStatus

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

class LoanState(TypedDict):
    application_id: str
    applicant_id: str
    applicant_profile: dict
    credit_history: dict
    loan_details: dict
    validation_result: dict
    profile_analysis: dict
    risk_analysis: dict
    decision: dict
    compliance_result: dict
    error: str

def validate_application(state: LoanState) -> LoanState:
    applicant_id = state.get("applicant_id", "")
    loan_amount = state.get("loan_details", {}).get("loan_amount", 0)
    tenure = state.get("loan_details", {}).get("tenure_months", 0)
    liabilities = state.get("loan_details", {}).get("existing_liabilities", 0)

    is_valid = all([
        applicant_id,
        loan_amount > 0,
        tenure > 0,
        liabilities >= 0
    ])

    state["validation_result"] = {
        "is_valid": is_valid,
        "status": "VALIDATED" if is_valid else "INVALID",
        "timestamp": datetime.now().isoformat()
    }

    return state

def profile_analysis(state: LoanState) -> LoanState:
    applicant_id = state.get("applicant_id")

    from database.config import SessionLocal
    from database.models import Applicant, CreditHistory

    db = SessionLocal()
    try:
        applicant = db.query(Applicant).filter_by(applicant_id=applicant_id).first()
        credit_history = db.query(CreditHistory).filter_by(applicant_id=applicant_id).first()

        if not applicant:
            state["error"] = f"Applicant {applicant_id} not found"
            return state

        employment_risk_map = {
            "Employed": "LOW",
            "Self-Employed": "MEDIUM",
            "Freelancer": "HIGH",
            "Retired": "MEDIUM"
        }

        income_stability_map = {
            "Employed": 0.85,
            "Self-Employed": 0.65,
            "Freelancer": 0.55,
            "Retired": 0.70
        }

        state["applicant_profile"] = {
            "applicant_id": applicant.applicant_id,
            "age": applicant.age,
            "income": applicant.income,
            "employment_type": applicant.employment_type,
            "income_stability_score": income_stability_map.get(applicant.employment_type, 0.5),
            "employment_risk": employment_risk_map.get(applicant.employment_type, "UNKNOWN")
        }

        if credit_history:
            state["credit_history"] = {
                "credit_score": credit_history.credit_score,
                "payment_history": credit_history.payment_history,
                "number_of_inquiries": credit_history.number_of_inquiries,
                "defaulted_loans": credit_history.defaulted_loans
            }

        state["profile_analysis"] = {
            "status": "ANALYZED",
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        state["error"] = str(e)
    finally:
        db.close()

    return state

def risk_analysis(state: LoanState) -> LoanState:
    profile = state.get("applicant_profile", {})
    credit = state.get("credit_history", {})
    loan = state.get("loan_details", {})

    income = profile.get("income", 1)
    liabilities = loan.get("existing_liabilities", 0)
    credit_score = credit.get("credit_score", 600)
    loan_amount = loan.get("loan_amount", 0)
    tenure = loan.get("tenure_months", 12)

    dti_ratio = liabilities / income if income > 0 else 0
    dti_risk = "LOW" if dti_ratio <= 0.36 else "MEDIUM" if dti_ratio <= 0.50 else "HIGH"

    credit_risk = "VERY_LOW" if credit_score >= 750 else "LOW" if credit_score >= 700 else "MEDIUM" if credit_score >= 650 else "HIGH"

    loan_to_income = loan_amount / income if income > 0 else 0
    anomalies = []
    if loan_to_income > 5:
        anomalies.append(f"High loan-to-income ratio: {loan_to_income:.2f}")

    location_risk = loan.get("location", "Unknown")
    location_score = 0.25 if location_risk in ["Metropolitan", "Urban"] else 0.50

    state["risk_analysis"] = {
        "dti_ratio": round(dti_ratio, 2),
        "dti_risk": dti_risk,
        "credit_risk": credit_risk,
        "loan_to_income_ratio": round(loan_to_income, 2),
        "anomalies": anomalies,
        "location_risk_score": location_score,
        "status": "ANALYZED",
        "timestamp": datetime.now().isoformat()
    }

    return state

def make_decision(state: LoanState) -> LoanState:
    risk = state.get("risk_analysis", {})
    profile = state.get("applicant_profile", {})
    credit = state.get("credit_history", {})

    dti_risk_score = 10 if risk.get("dti_risk") == "LOW" else 30 if risk.get("dti_risk") == "MEDIUM" else 60
    credit_risk_score = 5 if risk.get("credit_risk") == "VERY_LOW" else 15 if risk.get("credit_risk") == "LOW" else 30 if risk.get("credit_risk") == "MEDIUM" else 50
    anomaly_score = len(risk.get("anomalies", [])) * 5

    weights = {"dti": 0.40, "credit": 0.35, "anomalies": 0.25}
    final_risk_score = (
        dti_risk_score * weights["dti"] +
        credit_risk_score * weights["credit"] +
        anomaly_score * weights["anomalies"]
    )

    if final_risk_score < 25:
        classification = ApplicationStatus.APPROVED
        confidence = 0.90
    elif final_risk_score < 50:
        classification = ApplicationStatus.APPROVED
        confidence = 0.75
    elif final_risk_score < 70:
        classification = ApplicationStatus.REVIEW
        confidence = 0.70
    else:
        classification = ApplicationStatus.REJECTED
        confidence = 0.85

    key_factors = []
    if profile.get("income_stability_score", 0) > 0.7:
        key_factors.append("Strong employment stability")
    if credit.get("payment_history") == "EXCELLENT":
        key_factors.append("Excellent credit history")
    if risk.get("dti_ratio", 1) <= 0.36:
        key_factors.append("Healthy debt-to-income ratio")

    state["decision"] = {
        "classification": classification.value,
        "risk_score": round(final_risk_score, 2),
        "confidence_level": round(confidence * 100, 2),
        "key_factors": key_factors,
        "explanation": f"Decision based on risk score: {final_risk_score:.2f}",
        "timestamp": datetime.now().isoformat()
    }

    return state

def compliance_and_notification(state: LoanState) -> LoanState:
    db = SessionLocal()
    try:
        decision = state.get("decision", {})
        application_id = state.get("application_id")
        applicant_id = state.get("applicant_id")
        loan = state.get("loan_details", {})
        risk = state.get("risk_analysis", {})

        app = db.query(LoanApplication).filter_by(application_id=application_id).first()
        if app:
            app.status = decision.get("classification", "PENDING")
            db.commit()

        state["compliance_result"] = {
            "action": "LOGGED",
            "application_id": application_id,
            "decision": decision.get("classification"),
            "notification_sent": True,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        state["error"] = str(e)
    finally:
        db.close()

    return state

def create_workflow_graph():
    workflow = StateGraph(LoanState)

    workflow.add_node("validate", validate_application)
    workflow.add_node("profile_analysis", profile_analysis)
    workflow.add_node("risk_analysis", risk_analysis)
    workflow.add_node("decision", make_decision)
    workflow.add_node("compliance", compliance_and_notification)

    workflow.add_edge("validate", "profile_analysis")
    workflow.add_edge("profile_analysis", "risk_analysis")
    workflow.add_edge("risk_analysis", "decision")
    workflow.add_edge("decision", "compliance")
    workflow.add_edge("compliance", END)

    workflow.set_entry_point("validate")

    return workflow.compile()

async def process_loan_application(loan_data: dict) -> dict:
    graph = create_workflow_graph()

    initial_state = LoanState(
        application_id=loan_data.get("application_id", str(uuid.uuid4())),
        applicant_id=loan_data.get("applicant_id"),
        applicant_profile={},
        credit_history={},
        loan_details={
            "loan_amount": loan_data.get("loan_amount", 0),
            "tenure_months": loan_data.get("tenure_months", 12),
            "existing_liabilities": loan_data.get("existing_liabilities", 0),
            "location": loan_data.get("location", "Unknown")
        },
        validation_result={},
        profile_analysis={},
        risk_analysis={},
        decision={},
        compliance_result={},
        error=""
    )

    result = graph.invoke(initial_state)

    return result
