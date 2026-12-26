# LoanShield

**Intelligent Loan Risk Assessment & Decision Support Platform**

**Live Demo:** https://loanshield-ilkk.onrender.com

## Overview

LoanShield is a web-based application built with Python and Flask that helps users evaluate loan applications through machine learning.

It provides estimated loan risk assessments, monthly EMI calculations, financial insights, scenario comparisons, assessment history, and downloadable PDF reports.

## Key Features

- **Loan Risk Assessment:** Evaluate loan applications using applicant and financial details.
- **EMI Calculator:** Calculate monthly repayments with multiple illustrative interest rates.
- **Financial Details:** Record active loans and pending loan applications.
- **Risk Analysis:** View estimated approval scores, risk levels, and feature explanations.
- **Scenario Analysis:** Compare different income, loan amount, and repayment term scenarios.
- **Dashboard:** View assessment summaries and financial insights.
- **Assessment History:** Search, filter, and manage previous assessments.
- **PDF Reports:** Generate downloadable reports with applicant details and assessment results.

## Screenshots

### Home Page

![LoanShield Home Page](docs/screenshots/home.png)

### Assessment Result

![LoanShield Assessment Result](docs/screenshots/assessment-result.png)

## Technology Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, Bootstrap, JavaScript
- **Machine Learning:** XGBoost, Scikit-learn
- **Data Processing:** Pandas, NumPy, SciPy
- **Explainability:** SHAP
- **Database:** SQLite
- **PDF Generation:** ReportLab

## Project Structure

```text
LoanShield/
├── app/            # Flask application, templates, static assets, database, PDF reports
├── data/           # Loan dataset
├── docs/           # Project screenshots
├── ml/             # Model evaluation script
├── models/         # Trained model artifacts and metadata
├── notebooks/      # Exploratory data analysis notebook
├── .env.example
├── .gitignore
├── Procfile
├── README.md
├── render.yaml
├── requirements.txt
└── runtime.txt
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd LoanShield
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and configure a secure `SECRET_KEY`.

Generate one using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep your `.env` file private and never commit it to Git.

### 5. Run the Application

```bash
python -m app.app
```

Open the application at:

```text
http://127.0.0.1:5000
```

## How It Works

1. Enter applicant and financial details.
2. Calculate estimated monthly EMI.
3. Submit the application for risk assessment.
4. Review the estimated result, risk level, and financial insights.
5. Compare alternative scenarios.
6. View previous assessments or download a PDF report.

---

**LoanShield — Making Loan Risk Assessment Easier to Understand.**
