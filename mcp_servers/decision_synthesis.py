import os
import json
from fastmcp.server import FastMCP

app = FastMCP("decision-synthesis")

@app.tool()
def synthesize_decision(applicant_profile: dict, credit_history: dict,
                       dti_analysis: dict, credit_risk: dict,
                       anomalies: dict, location_risk: dict) -> dict:
    scores = calculate_risk_scores(
        credit_history,
        dti_analysis,
        credit_risk,
        anomalies,
        location_risk
    )

    final_risk_score = scores["final_risk_score"]
    confidence_level = scores["confidence_level"]

    if final_risk_score < 25:
        classification = "APPROVED"
        decision_reason = "Low risk profile with strong creditworthiness"
    elif final_risk_score < 50:
        classification = "APPROVED"
        decision_reason = "Acceptable risk profile with moderate creditworthiness"
    elif final_risk_score < 70:
        classification = "REVIEW"
        decision_reason = "Risk factors present requiring manual review"
    else:
        classification = "REJECTED"
        decision_reason = "High risk profile, likely rejection"

    key_factors = extract_key_factors(
        applicant_profile,
        credit_history,
        dti_analysis,
        anomalies,
        location_risk
    )

    return {
        "classification": classification,
        "risk_score": final_risk_score,
        "confidence_level": confidence_level,
        "decision_reason": decision_reason,
        "key_factors": key_factors,
        "detailed_scores": scores,
        "recommendation": get_recommendation(classification, final_risk_score)
    }

def calculate_risk_scores(credit_history: dict, dti_analysis: dict,
                         credit_risk: dict, anomalies: dict,
                         location_risk: dict) -> dict:
    credit_score_component = 100 - credit_risk.get("risk_percentage", 50)
    dti_risk_value = get_dti_score(dti_analysis.get("dti_risk_level", "MEDIUM"))
    anomaly_score = min(20, anomalies.get("anomaly_count", 0) * 5)
    location_score = location_risk.get("risk_score", 0.50) * 100

    weights = {
        "credit": 0.40,
        "dti": 0.30,
        "anomalies": 0.15,
        "location": 0.15
    }

    final_risk_score = (
        (100 - credit_score_component) * weights["credit"] +
        dti_risk_value * weights["dti"] +
        anomaly_score * weights["anomalies"] +
        location_score * weights["location"]
    )

    confidence = min(95, 75 + (10 if anomalies.get("anomaly_count", 0) == 0 else 0))

    return {
        "credit_score_component": round(100 - credit_score_component, 2),
        "dti_risk_component": round(dti_risk_value, 2),
        "anomaly_component": round(anomaly_score, 2),
        "location_risk_component": round(location_score, 2),
        "final_risk_score": round(final_risk_score, 2),
        "confidence_level": round(confidence, 2)
    }

def get_dti_score(dti_risk: str) -> float:
    scores = {
        "LOW": 10,
        "MEDIUM": 30,
        "HIGH": 60,
        "VERY_HIGH": 90
    }
    return scores.get(dti_risk, 50)

def extract_key_factors(applicant_profile: dict, credit_history: dict,
                       dti_analysis: dict, anomalies: dict,
                       location_risk: dict) -> list:
    factors = []

    if applicant_profile.get("income_stability_score", 0) > 0.7:
        factors.append("Strong employment stability")
    else:
        factors.append(f"Employment risk: {applicant_profile.get('employment_risk', 'UNKNOWN')}")

    if credit_history.get("payment_history") == "EXCELLENT":
        factors.append("Excellent credit history")
    elif credit_history.get("payment_history_risk") == "HIGH":
        factors.append("Poor payment history")

    dti = dti_analysis.get("debt_to_income_ratio", 0)
    if dti <= 0.36:
        factors.append("Healthy debt-to-income ratio")
    else:
        factors.append(f"High debt-to-income ratio: {dti}")

    if anomalies.get("anomaly_count", 0) > 0:
        factors.extend(anomalies.get("anomalies", []))

    if location_risk.get("risk_level") == "HIGH":
        factors.append(f"Location risk: {location_risk.get('location')}")

    return factors[:5]

def get_recommendation(classification: str, risk_score: float) -> str:
    if classification == "APPROVED":
        return "Proceed with loan disbursement"
    elif classification == "REVIEW":
        return f"Manual review recommended due to risk score: {risk_score}"
    else:
        return "Recommend rejection or alternative lending options"

if __name__ == "__main__":
    port = int(os.getenv("DECISION_SYNTHESIS_PORT", 8003))
    print(f"Starting Decision Synthesis MCP Server on port {port}")
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
