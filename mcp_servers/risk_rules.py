import os
from fastmcp.server import FastMCP
from database.config import SessionLocal
from database.models import LoanApplication

app = FastMCP("risk-rules")

@app.tool()
def calculate_debt_to_income(income: float, liabilities: float) -> dict:
    if income <= 0:
        return {"error": "Invalid income", "debt_to_income_ratio": None}

    dti_ratio = liabilities / income
    dti_risk = assess_dti_risk(dti_ratio)

    return {
        "income": income,
        "total_liabilities": liabilities,
        "debt_to_income_ratio": round(dti_ratio, 2),
        "dti_risk_level": dti_risk
    }

@app.tool()
def assess_credit_risk(credit_score: int) -> dict:
    risk_level = get_credit_risk_level(credit_score)
    risk_percentage = calculate_risk_percentage(credit_score)

    return {
        "credit_score": credit_score,
        "risk_level": risk_level,
        "risk_percentage": risk_percentage,
        "recommendation": get_credit_recommendation(risk_level)
    }

@app.tool()
def check_loan_anomalies(loan_amount: float, tenure_months: int,
                         applicant_id: str, income: float) -> dict:
    anomalies = []

    loan_to_income_ratio = loan_amount / income if income > 0 else float('inf')
    if loan_to_income_ratio > 5:
        anomalies.append(f"High loan-to-income ratio: {loan_to_income_ratio:.2f}")

    monthly_payment = calculate_monthly_payment(loan_amount, tenure_months)
    if income > 0 and monthly_payment / (income / 12) > 0.5:
        anomalies.append(f"Monthly payment exceeds 50% of monthly income")

    if tenure_months > 300:
        anomalies.append("Unusual tenure period (over 25 years)")

    if loan_amount > 1000000:
        anomalies.append("High loan amount detected")

    return {
        "applicant_id": applicant_id,
        "loan_amount": loan_amount,
        "tenure_months": tenure_months,
        "loan_to_income_ratio": round(loan_to_income_ratio, 2),
        "anomalies_detected": len(anomalies) > 0,
        "anomalies": anomalies,
        "anomaly_count": len(anomalies)
    }

@app.tool()
def evaluate_location_risk(location: str) -> dict:
    high_risk_locations = ["Rural Area", "Developing Region"]
    medium_risk_locations = ["Suburban Area"]
    low_risk_locations = ["Metropolitan", "Major City", "Urban"]

    if location in high_risk_locations:
        risk_level = "HIGH"
        risk_score = 0.75
    elif location in medium_risk_locations:
        risk_level = "MEDIUM"
        risk_score = 0.50
    elif location in low_risk_locations:
        risk_level = "LOW"
        risk_score = 0.25
    else:
        risk_level = "MEDIUM"
        risk_score = 0.50

    return {
        "location": location,
        "risk_level": risk_level,
        "risk_score": risk_score
    }

def get_credit_risk_level(credit_score: int) -> str:
    if credit_score >= 750:
        return "VERY_LOW"
    elif credit_score >= 700:
        return "LOW"
    elif credit_score >= 650:
        return "MEDIUM"
    elif credit_score >= 600:
        return "HIGH"
    else:
        return "VERY_HIGH"

def calculate_risk_percentage(credit_score: int) -> float:
    if credit_score >= 750:
        return 5.0
    elif credit_score >= 700:
        return 10.0
    elif credit_score >= 650:
        return 20.0
    elif credit_score >= 600:
        return 35.0
    else:
        return 50.0

def get_credit_recommendation(risk_level: str) -> str:
    recommendations = {
        "VERY_LOW": "Proceed with approval",
        "LOW": "Likely to approve",
        "MEDIUM": "Requires detailed review",
        "HIGH": "Consider rejection or higher interest rate",
        "VERY_HIGH": "Recommend rejection"
    }
    return recommendations.get(risk_level, "Review required")

def assess_dti_risk(dti_ratio: float) -> str:
    if dti_ratio <= 0.36:
        return "LOW"
    elif dti_ratio <= 0.50:
        return "MEDIUM"
    elif dti_ratio <= 0.65:
        return "HIGH"
    else:
        return "VERY_HIGH"

def calculate_monthly_payment(loan_amount: float, tenure_months: int) -> float:
    if tenure_months == 0:
        return 0
    interest_rate = 0.08  # Assume 8% annual rate
    monthly_rate = interest_rate / 12
    if monthly_rate == 0:
        return loan_amount / tenure_months
    payment = loan_amount * (monthly_rate * (1 + monthly_rate)**tenure_months) / ((1 + monthly_rate)**tenure_months - 1)
    return payment

if __name__ == "__main__":
    port = int(os.getenv("RISK_RULES_PORT", 8002))
    print(f"Starting Risk Rules MCP Server on port {port}")
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
