import os
import json
from datetime import datetime
from fastmcp.server import FastMCP
from database.config import SessionLocal
from database.models import DecisionLog, ApplicationStatus

app = FastMCP("notification-system")

@app.tool()
def log_decision(application_id: str, applicant_id: str, decision: str,
                 risk_score: float, confidence_level: float,
                 debt_to_income_ratio: float, location_risk_score: float,
                 key_factors: list, explanation: str) -> dict:
    db = SessionLocal()
    try:
        decision_log = DecisionLog(
            application_id=application_id,
            applicant_id=applicant_id,
            decision=decision,
            risk_score=risk_score,
            confidence_level=confidence_level,
            debt_to_income_ratio=debt_to_income_ratio,
            location_risk_score=location_risk_score,
            key_factors=json.dumps(key_factors) if key_factors else None,
            explanation=explanation
        )

        db.add(decision_log)
        db.commit()

        return {
            "action": "LOGGED",
            "application_id": application_id,
            "decision": decision,
            "risk_score": risk_score,
            "timestamp": decision_log.created_at.isoformat() if decision_log.created_at else datetime.now().isoformat(),
            "message": f"Decision logged successfully for application {application_id}"
        }
    except Exception as e:
        db.rollback()
        return {
            "action": "FAILED",
            "error": str(e),
            "application_id": application_id
        }
    finally:
        db.close()

@app.tool()
def send_notification(applicant_id: str, application_id: str, status: str,
                     decision_details: dict = None) -> dict:
    notification_map = {
        "APPROVED": {
            "subject": "Loan Application Approved",
            "message": f"Congratulations! Your loan application {application_id} has been approved.",
            "action": "APPROVED"
        },
        "REJECTED": {
            "subject": "Loan Application Decision",
            "message": f"Unfortunately, your loan application {application_id} has been rejected.",
            "action": "REJECTED"
        },
        "REVIEW": {
            "subject": "Loan Application Under Review",
            "message": f"Your loan application {application_id} requires manual review. Our team will contact you shortly.",
            "action": "REVIEW"
        }
    }

    notification = notification_map.get(status, {
        "subject": "Loan Application Status Update",
        "message": f"Your loan application {application_id} status has been updated.",
        "action": "UPDATED"
    })

    return {
        "notification_sent": True,
        "applicant_id": applicant_id,
        "application_id": application_id,
        "subject": notification.get("subject"),
        "message": notification.get("message"),
        "timestamp": datetime.now().isoformat(),
        "channel": "EMAIL",
        "status": "SENT"
    }

@app.tool()
def get_decision_history(applicant_id: str, limit: int = 10) -> dict:
    db = SessionLocal()
    try:
        decisions = db.query(DecisionLog).filter_by(applicant_id=applicant_id).order_by(
            DecisionLog.created_at.desc()
        ).limit(limit).all()

        history = []
        for decision in decisions:
            history.append({
                "application_id": decision.application_id,
                "decision": decision.decision,
                "risk_score": decision.risk_score,
                "confidence_level": decision.confidence_level,
                "created_at": decision.created_at.isoformat() if decision.created_at else None
            })

        return {
            "applicant_id": applicant_id,
            "total_applications": len(history),
            "decisions": history
        }
    except Exception as e:
        return {
            "error": str(e),
            "applicant_id": applicant_id
        }
    finally:
        db.close()

if __name__ == "__main__":
    port = int(os.getenv("NOTIFICATION_SYSTEM_PORT", 8004))
    print(f"Starting Notification System MCP Server on port {port}")
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
