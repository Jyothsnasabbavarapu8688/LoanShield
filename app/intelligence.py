"""Risk classification, Indian Rupee formatting, and financial indicator helpers."""

from __future__ import annotations

from typing import Any

from app.config import (
    ILLUSTRATIVE_ANNUAL_RATE_PCT,
    RISK_LOW_THRESHOLD,
    RISK_MEDIUM_THRESHOLD,
)


RESPONSIBLE_USE_DISCLAIMER = (
    "LoanShield is a decision-support and screening tool — not a bank or lending authority. "
    "Results and estimated scores are derived from historical dataset patterns (n=614) and do not "
    "represent a guaranteed loan approval or rejection. Actual lending decisions require formal "
    "verification, income documentation, credit bureau checks, and lender-specific policy review."
)


def format_inr(value: Any, *, symbol: str = "₹", show_decimals: bool = False) -> str:
    """Format a numeric amount using Indian comma grouping (e.g., ₹2,00,000)."""
    if value is None or value == "":
        return "-"
    try:
        num = float(value)
    except (TypeError, ValueError):
        return "-"

    neg = num < 0
    num = abs(num)
    if show_decimals:
        formatted = f"{num:.2f}"
        int_part, dec_part = formatted.split(".")
    else:
        int_part = str(int(round(num)))
        dec_part = ""

    if len(int_part) > 3:
        last_three = int_part[-3:]
        rest = int_part[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        int_part = ",".join(reversed(groups)) + "," + last_three

    result = f"{symbol}{int_part}" + (f".{dec_part}" if show_decimals else "")
    return f"-{result}" if neg else result


def classify_risk(
    prediction_score: float,
    low_threshold: float = RISK_LOW_THRESHOLD,
    medium_threshold: float = RISK_MEDIUM_THRESHOLD,
) -> dict[str, Any]:
    """Map an estimated model approval score [0, 1] to a structured risk tier."""
    score = max(0.0, min(1.0, float(prediction_score)))
    if score >= low_threshold:
        return {
            "category": "Low Risk",
            "slug": "low",
            "badge_class": "risk-low",
            "description": (
                f"Estimated score ({score * 100:.1f}%) is at or above the {low_threshold * 100:.0f}% "
                "Low Risk threshold based on historical patterns."
            ),
            "threshold_rule": f"Score ≥ {low_threshold * 100:.0f}%",
        }
    if score >= medium_threshold:
        return {
            "category": "Medium Risk",
            "slug": "medium",
            "badge_class": "risk-medium",
            "description": (
                f"Estimated score ({score * 100:.1f}%) falls in the moderate review band "
                f"({medium_threshold * 100:.0f}%–{(low_threshold * 100) - 0.1:.1f}%). Additional review is recommended."
            ),
            "threshold_rule": f"{medium_threshold * 100:.0f}% ≤ Score < {low_threshold * 100:.0f}%",
        }
    return {
        "category": "High Risk",
        "slug": "high",
        "badge_class": "risk-high",
        "description": (
            f"Estimated score ({score * 100:.1f}%) is below the {medium_threshold * 100:.0f}% "
            "threshold, indicating elevated estimated risk."
        ),
        "threshold_rule": f"Score < {medium_threshold * 100:.0f}%",
    }


def compute_financial_indicators(
    normalized_input: dict[str, Any],
    *,
    annual_rate_pct: float | None = None,
) -> dict[str, Any]:
    """Calculate transparent financial ratios from validated applicant inputs.

    Note on units: `LoanAmount` in `normalized_input` is stored in thousands to match
    the preserved 20-feature XGBoost artifact. `loan_principal` converts it back to Rupees.
    """
    app_income = float(normalized_input["ApplicantIncome"])
    coapp_income = float(normalized_input["CoapplicantIncome"])
    loan_amount_k = float(normalized_input["LoanAmount"])
    loan_term_months = float(normalized_input["Loan_Amount_Term"])
    credit_history = int(normalized_input["Credit_History"])
    dependents_raw = str(normalized_input.get("Dependents", "0")).strip()
    dependents_count = 3 if dependents_raw == "3+" else int(dependents_raw) if dependents_raw.isdigit() else 0

    active_loans = int(normalized_input.get("ActiveLoans", 0) or 0)
    pending_apps = int(normalized_input.get("PendingLoanApplications", 0) or 0)

    selected_rate = (
        float(annual_rate_pct)
        if annual_rate_pct is not None
        else float(normalized_input.get("InterestRate", ILLUSTRATIVE_ANNUAL_RATE_PCT))
    )
    selected_rate = max(0.0, min(40.0, selected_rate))

    total_monthly_income = app_income + coapp_income
    annual_household_income = total_monthly_income * 12.0
    loan_principal = loan_amount_k * 1000.0

    loan_to_annual_income = (
        round(loan_principal / annual_household_income, 2) if annual_household_income > 0 else None
    )
    loan_to_monthly_income = (
        round(loan_principal / total_monthly_income, 1) if total_monthly_income > 0 else None
    )

    # Reducing-balance EMI calculation (clearly labeled as illustrative)
    monthly_rate = (selected_rate / 100.0) / 12.0
    estimated_emi: float | None = None
    emi_to_income_pct: float | None = None
    if loan_term_months > 0 and loan_principal > 0:
        if monthly_rate > 0:
            factor = (1.0 + monthly_rate) ** loan_term_months
            estimated_emi = loan_principal * monthly_rate * factor / (factor - 1.0)
        else:
            estimated_emi = loan_principal / loan_term_months
        if total_monthly_income > 0:
            emi_to_income_pct = round((estimated_emi / total_monthly_income) * 100.0, 1)

    income_per_person = round(total_monthly_income / (1 + dependents_count), 0)

    scale_warnings: list[str] = []
    if app_income > 25000:
        scale_warnings.append(
            "Applicant income is above the typical range of the historical dataset "
            f"(median {format_inr(3812)}; 75th percentile {format_inr(5795)}). Estimates outside this range may be less reliable."
        )
    if loan_amount_k > 400:
        scale_warnings.append(
            "Requested loan amount exceeds the typical range of historical samples "
            f"(median {format_inr(128000)}; 75th percentile {format_inr(168000)})."
        )

    return {
        "applicant_income": app_income,
        "coapplicant_income": coapp_income,
        "total_monthly_income": total_monthly_income,
        "annual_household_income": annual_household_income,
        "loan_amount_thousands": loan_amount_k,
        "loan_principal": loan_principal,
        "loan_term_months": int(loan_term_months),
        "loan_term_years": round(loan_term_months / 12.0, 1),
        "credit_history_label": "Good (1)" if credit_history == 1 else "Poor / Issues (0)",
        "credit_history_code": credit_history,
        "dependents_count": dependents_count,
        "active_loans": active_loans,
        "pending_loan_applications": pending_apps,
        "loan_to_annual_income_ratio": loan_to_annual_income,
        "loan_to_monthly_income_months": loan_to_monthly_income,
        "estimated_emi": round(estimated_emi, 2) if estimated_emi is not None else None,
        "emi_to_income_pct": emi_to_income_pct,
        "illustrative_rate_pct": round(selected_rate, 2),
        "income_per_household_member": income_per_person,
        "has_coapplicant_income": coapp_income > 0,
        "scale_warnings": scale_warnings,
    }


def build_decision_intelligence_summary(
    *,
    prediction: int,
    prediction_score: float,
    risk_info: dict[str, Any],
    indicators: dict[str, Any],
    shap_data: dict[str, Any],
    normalized_input: dict[str, Any],
) -> dict[str, Any]:
    """Generate a structured, transparent summary grounded in model output and applicant details."""
    contributions = shap_data.get("contributions", [])
    top_positive = [c for c in contributions if c["shap_value"] > 0.005][:4]
    top_negative = [c for c in contributions if c["shap_value"] < -0.005][:4]

    positive_indicators: list[str] = []
    risk_indicators: list[str] = []
    review_areas: list[str] = []

    if indicators["credit_history_code"] == 1:
        positive_indicators.append(
            "Credit history meets prior repayment expectations (Good)."
        )
    else:
        risk_indicators.append(
            "Credit history reflects prior repayment issues, which strongly lowers estimated approval likelihood."
        )
        review_areas.append("Review credit bureau records to check the nature and recency of past repayment issues.")

    if indicators["has_coapplicant_income"]:
        positive_indicators.append(
            f"Co-applicant adds {format_inr(indicators['coapplicant_income'])} per month to household repayment capacity."
        )

    lti = indicators["loan_to_annual_income_ratio"]
    if lti is not None:
        if lti <= 3.0:
            positive_indicators.append(
                f"Loan-to-annual-income ratio ({lti:.2f}x) is within a comfortable range relative to household income."
            )
        elif lti <= 5.0:
            review_areas.append(
                f"Loan-to-annual-income ratio ({lti:.2f}x) is moderate; review existing monthly obligations."
            )
        else:
            risk_indicators.append(
                f"Loan-to-annual-income ratio ({lti:.2f}x) is high relative to stated household income."
            )
            review_areas.append("Check whether a lower loan amount, longer term, or additional co-applicant income improves affordability.")

    emi_pct = indicators["emi_to_income_pct"]
    if emi_pct is not None:
        if emi_pct <= 35.0:
            positive_indicators.append(
                f"Illustrative EMI burden ({emi_pct:.1f}% of monthly income at {indicators['illustrative_rate_pct']:.1f}% p.a.) appears manageable before other debts."
            )
        elif emi_pct <= 50.0:
            review_areas.append(
                f"Illustrative EMI burden ({emi_pct:.1f}% of monthly income) leaves moderate room for other expenses."
            )
        else:
            risk_indicators.append(
                f"Illustrative EMI burden ({emi_pct:.1f}% of monthly income) exceeds 50% of stated gross household income."
            )

    active_loans = indicators.get("active_loans", 0)
    pending_apps = indicators.get("pending_loan_applications", 0)
    if active_loans > 0:
        review_areas.append(
            f"Applicant reported {active_loans} active loan(s). Existing EMIs should be checked separately as they are not part of the automated score."
        )
    if pending_apps > 0:
        review_areas.append(
            f"Applicant reported {pending_apps} pending loan application(s). Multiple concurrent applications may affect lender review."
        )

    if str(normalized_input.get("Self_Employed", "")).lower() == "yes":
        review_areas.append("Self-employed profiles typically require multi-year income tax returns or bank statement checks.")

    if indicators["dependents_count"] >= 3:
        review_areas.append("Higher household dependent count may affect monthly disposable income.")

    if not review_areas:
        review_areas.append("Verify standard KYC, bank statements, employment proof, and any existing obligations.")

    for warning in indicators.get("scale_warnings", []):
        review_areas.append(warning)

    outcome_phrase = "estimated as Likely Approved" if prediction == 1 else "flagged as Likely Not Approved / Needs Review"
    overview = (
        f"This application is {outcome_phrase} with an estimated score of {prediction_score * 100:.1f}% "
        f"({risk_info['category']}). Results combine the automated model estimate with practical affordability checks. "
        f"Final lending decisions always remain with the lender."
    )

    if prediction == 1:
        suggestions = [
            "Prepare income proof, bank statements, and identity verification documents.",
            "Keep existing debt obligations and credit utilization low before formally applying.",
            "Confirm actual lender interest rates, fees, and eligibility terms before committing.",
        ]
    else:
        suggestions = [
            "Use the Scenario Lab to compare how adjusting loan amount, repayment term, or income changes the estimate.",
            "Check your credit bureau report for any past issues or reporting errors.",
            "Consider applying with a co-applicant or requesting a smaller loan amount.",
        ]

    key_drivers = []
    for item in shap_data.get("top_drivers", [])[:5]:
        effect = "pushed toward approval" if item["shap_value"] > 0 else "pushed toward risk / rejection"
        key_drivers.append(
            f"{item['label']} ({item['shap_value']:+.3f} log-odds) {effect}."
        )

    return {
        "overview": overview,
        "positive_indicators": positive_indicators or ["No standout rule-based positive indicators beyond baseline profile inputs."],
        "risk_indicators": risk_indicators or ["No major rule-based risk flags triggered by stated financial inputs."],
        "key_drivers": key_drivers,
        "top_positive_shap": top_positive,
        "top_negative_shap": top_negative,
        "review_areas": review_areas,
        "suggestions": suggestions,
        "disclaimer": RESPONSIBLE_USE_DISCLAIMER,
    }
