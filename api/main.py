import os
import uuid
import asyncio
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging

from database.config import SessionLocal, engine
from database.models import Base, Applicant, LoanApplication, CreditHistory, DecisionLog, ApplicationStatus
from api.schemas import LoanApplicationRequest, DecisionResponse, ApplicationStatusResponse, HealthCheckResponse
from orchestration.graph import process_loan_application

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Loan Approval AI System API",
    description="Multi-Agent Agentic AI for Loan Application Analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")

@app.get("/api/health", response_model=HealthCheckResponse)
async def health_check():
    db = SessionLocal()
    try:
        db.execute("SELECT 1")
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "disconnected"
    finally:
        db.close()

    return HealthCheckResponse(
        status="healthy" if db_status == "connected" else "degraded",
        timestamp=datetime.now().isoformat(),
        database=db_status
    )

@app.post("/api/applications/submit", response_model=DecisionResponse)
async def submit_loan_application(request: LoanApplicationRequest):
    db = SessionLocal()
    try:
        existing_applicant = db.query(Applicant).filter_by(applicant_id=request.applicant_id).first()
        if not existing_applicant:
            new_applicant = Applicant(
                applicant_id=request.applicant_id,
                age=request.age,
                income=request.income,
                employment_type=request.employment_type,
                credit_score=request.credit_score
            )
            db.add(new_applicant)

        if not db.query(CreditHistory).filter_by(applicant_id=request.applicant_id).first():
            credit_history = CreditHistory(
                applicant_id=request.applicant_id,
                credit_score=request.credit_score,
                payment_history="GOOD" if request.credit_score >= 650 else "FAIR"
            )
            db.add(credit_history)

        db.commit()

        application_id = str(uuid.uuid4())
        loan_app = LoanApplication(
            application_id=application_id,
            applicant_id=request.applicant_id,
            loan_amount=request.loan_amount,
            loan_tenure_months=request.tenure_months,
            existing_liabilities=request.existing_liabilities,
            location=request.location,
            status=ApplicationStatus.PENDING
        )
        db.add(loan_app)
        db.commit()

        loan_data = {
            "application_id": application_id,
            "applicant_id": request.applicant_id,
            "loan_amount": request.loan_amount,
            "tenure_months": request.tenure_months,
            "existing_liabilities": request.existing_liabilities,
            "location": request.location
        }

        result = await process_loan_application(loan_data)

        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])

        decision = result.get("decision", {})
        compliance = result.get("compliance_result", {})

        decision_log = DecisionLog(
            application_id=application_id,
            applicant_id=request.applicant_id,
            decision=decision.get("classification", "PENDING"),
            risk_score=decision.get("risk_score", 0),
            confidence_level=decision.get("confidence_level", 0),
            debt_to_income_ratio=result.get("risk_analysis", {}).get("dti_ratio", 0),
            location_risk_score=result.get("risk_analysis", {}).get("location_risk_score", 0),
            key_factors=str(decision.get("key_factors", [])),
            explanation=decision.get("explanation", "")
        )
        db.add(decision_log)

        loan_app.status = decision.get("classification", ApplicationStatus.PENDING)
        db.commit()

        return DecisionResponse(
            application_id=application_id,
            applicant_id=request.applicant_id,
            decision=decision.get("classification", "PENDING"),
            risk_score=decision.get("risk_score", 0),
            confidence_level=decision.get("confidence_level", 0),
            key_factors=decision.get("key_factors", []),
            explanation=decision.get("explanation", ""),
            timestamp=datetime.now().isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing loan application: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/api/applications/{application_id}", response_model=ApplicationStatusResponse)
async def get_application_status(application_id: str):
    db = SessionLocal()
    try:
        loan_app = db.query(LoanApplication).filter_by(application_id=application_id).first()
        if not loan_app:
            raise HTTPException(status_code=404, detail="Application not found")

        decision_log = db.query(DecisionLog).filter_by(application_id=application_id).first()

        decision_response = None
        if decision_log:
            decision_response = DecisionResponse(
                application_id=decision_log.application_id,
                applicant_id=decision_log.applicant_id,
                decision=decision_log.decision,
                risk_score=decision_log.risk_score,
                confidence_level=decision_log.confidence_level,
                key_factors=eval(decision_log.key_factors) if decision_log.key_factors else [],
                explanation=decision_log.explanation or "",
                timestamp=decision_log.created_at.isoformat() if decision_log.created_at else ""
            )

        return ApplicationStatusResponse(
            application_id=loan_app.application_id,
            applicant_id=loan_app.applicant_id,
            status=loan_app.status,
            created_at=loan_app.created_at,
            updated_at=loan_app.updated_at,
            decision=decision_response
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching application status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/api/applications")
async def list_applications(skip: int = 0, limit: int = 10):
    db = SessionLocal()
    try:
        applications = db.query(LoanApplication).offset(skip).limit(limit).all()
        return {
            "total": db.query(LoanApplication).count(),
            "skip": skip,
            "limit": limit,
            "applications": [
                {
                    "application_id": app.application_id,
                    "applicant_id": app.applicant_id,
                    "status": app.status,
                    "created_at": app.created_at.isoformat() if app.created_at else None
                }
                for app in applications
            ]
        }
    except Exception as e:
        logger.error(f"Error listing applications: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("API_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
