import streamlit as st
import requests
import os
from datetime import datetime

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Loan Approval AI System",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Intelligent Loan Approval System")
st.markdown("Powered by Multi-Agent Agentic AI")

tab1, tab2, tab3 = st.tabs(["New Application", "Check Status", "History"])

with tab1:
    st.header("Submit Loan Application")

    col1, col2 = st.columns(2)

    with col1:
        applicant_id = st.text_input("Applicant ID", placeholder="e.g., APP001")
        age = st.number_input("Age", min_value=18, max_value=100, value=30)
        income = st.number_input("Annual Income ($)", min_value=0.0, value=50000.0)
        employment_type = st.selectbox(
            "Employment Type",
            ["Employed", "Self-Employed", "Freelancer", "Retired"]
        )

    with col2:
        credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=700)
        loan_amount = st.number_input("Loan Amount ($)", min_value=0.0, value=100000.0)
        tenure_months = st.number_input("Loan Tenure (months)", min_value=1, max_value=360, value=60)
        existing_liabilities = st.number_input("Existing Liabilities ($)", min_value=0.0, value=0.0)

    location = st.selectbox(
        "Location",
        ["Metropolitan", "Urban", "Suburban Area", "Rural Area", "Developing Region"]
    )

    if st.button("Submit Application", key="submit_btn", use_container_width=True):
        if not applicant_id:
            st.error("Please enter an Applicant ID")
        else:
            with st.spinner("Processing your application..."):
                payload = {
                    "applicant_id": applicant_id,
                    "age": age,
                    "income": income,
                    "employment_type": employment_type,
                    "credit_score": credit_score,
                    "loan_amount": loan_amount,
                    "tenure_months": tenure_months,
                    "existing_liabilities": existing_liabilities,
                    "location": location
                }

                try:
                    response = requests.post(
                        f"{API_URL}/api/applications/submit",
                        json=payload,
                        timeout=30
                    )

                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.last_application_id = result.get("application_id")

                        st.success("Application submitted successfully!")

                        col1, col2, col3 = st.columns(3)

                        decision = result.get("decision", "PENDING")
                        if decision == "APPROVED":
                            col1.metric("Decision", "✅ APPROVED")
                        elif decision == "REJECTED":
                            col1.metric("Decision", "❌ REJECTED")
                        else:
                            col1.metric("Decision", "⏳ UNDER REVIEW")

                        col2.metric("Risk Score", f"{result.get('risk_score', 0):.2f}/100")
                        col3.metric("Confidence", f"{result.get('confidence_level', 0):.1f}%")

                        st.markdown("---")

                        st.subheader("Decision Details")

                        details_col1, details_col2 = st.columns(2)

                        with details_col1:
                            st.write("**Application ID:**", result.get("application_id"))
                            st.write("**Processing Time:**", result.get("timestamp"))

                        with details_col2:
                            st.write("**Applicant ID:**", result.get("applicant_id"))

                        st.markdown("---")

                        st.subheader("Key Decision Factors")
                        key_factors = result.get("key_factors", [])
                        if key_factors:
                            for factor in key_factors:
                                st.write(f"• {factor}")
                        else:
                            st.write("No specific factors identified")

                        st.markdown("---")

                        st.subheader("Explanation")
                        st.info(result.get("explanation", "No explanation available"))

                    else:
                        error_msg = response.json().get("detail", "Unknown error")
                        st.error(f"Error: {error_msg}")

                except requests.exceptions.Timeout:
                    st.error("Request timed out. Please try again.")
                except requests.exceptions.ConnectionError:
                    st.error("Unable to connect to the API. Is the server running?")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

with tab2:
    st.header("Check Application Status")

    application_id = st.text_input("Enter Application ID", placeholder="e.g., 123e4567-e89b-12d3-a456-426614174000")

    if st.button("Search", key="search_btn", use_container_width=True):
        if not application_id:
            st.error("Please enter an Application ID")
        else:
            with st.spinner("Fetching application status..."):
                try:
                    response = requests.get(
                        f"{API_URL}/api/applications/{application_id}",
                        timeout=10
                    )

                    if response.status_code == 200:
                        result = response.json()

                        st.success("Application found!")

                        col1, col2, col3 = st.columns(3)

                        status = result.get("status")
                        if status == "APPROVED":
                            col1.metric("Status", "✅ APPROVED")
                        elif status == "REJECTED":
                            col1.metric("Status", "❌ REJECTED")
                        else:
                            col1.metric("Status", "⏳ UNDER REVIEW")

                        col2.metric("Applicant ID", result.get("applicant_id"))
                        col3.metric("Created At", result.get("created_at", "N/A")[:10])

                        decision = result.get("decision")
                        if decision:
                            st.markdown("---")
                            st.subheader("Decision Details")

                            dcol1, dcol2, dcol3 = st.columns(3)

                            dcol1.metric("Risk Score", f"{decision.get('risk_score', 0):.2f}")
                            dcol2.metric("Confidence", f"{decision.get('confidence_level', 0):.1f}%")
                            dcol3.metric("Decision", decision.get("decision"))

                            st.markdown("---")

                            st.subheader("Key Factors")
                            factors = decision.get("key_factors", [])
                            if factors:
                                for factor in factors:
                                    st.write(f"• {factor}")

                            st.markdown("---")

                            st.subheader("Explanation")
                            st.info(decision.get("explanation", "No explanation available"))

                    else:
                        st.error("Application not found")

                except requests.exceptions.ConnectionError:
                    st.error("Unable to connect to the API. Is the server running?")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

with tab3:
    st.header("Recent Applications")

    try:
        response = requests.get(
            f"{API_URL}/api/applications?skip=0&limit=20",
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()
            applications = result.get("applications", [])

            if applications:
                st.write(f"**Total Applications:** {result.get('total', 0)}")

                for app in applications:
                    with st.expander(f"Application: {app['application_id'][:8]}... - {app['applicant_id']}"):
                        col1, col2 = st.columns(2)
                        col1.write(f"**Status:** {app['status']}")
                        col2.write(f"**Created:** {app['created_at']}")
            else:
                st.info("No applications found")

        else:
            st.error("Unable to fetch applications")

    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to the API. Is the server running?")
    except Exception as e:
        st.error(f"Error: {str(e)}")

st.markdown("---")
st.markdown("*Powered by Multi-Agent Agentic AI | Anthropic Claude Sonnet 4.6*")
