# PlaceMux – Matching Quality Sign-off (Phase 2 Task 10)

## Project Overview

PlaceMux – Matching Quality Sign-off is a production-ready Streamlit dashboard developed to evaluate whether monetization changes affect the platform's matching quality. The application provides live KPIs, payment monitoring, matching quality analysis, monetization impact, automated quality sign-off, data validation, and exportable reports.

The dashboard supports both generated sample data and uploaded CSV files, making it suitable for demonstrations as well as real-world testing.

---

# Features

- Live Streamlit dashboard
- Executive KPI cards
- Payment Monitoring Dashboard
- Matching Quality Analysis
- Accuracy, Precision, Recall & F1 Score
- Revenue Lift Analysis
- Monetization Impact Dashboard
- Data Validation Dashboard
- Automatic Quality Sign-off
- CSV Upload Support
- Auto-generated Sample Data
- Duplicate Record Detection
- Missing Value Handling
- Invalid Record Detection
- Failed Payment Tracking
- Refund Transaction Monitoring
- Export KPI Reports
- Export Cleaned Transaction Reports
- Streamlit Caching
- Modular Project Architecture

---

# Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib

---

# Folder Structure

```
PlaceMux-Task10-Matching-Quality-Signoff

│── app.py
│── README.md
│── requirements.txt
│── .gitignore
│
├── data/
│
├── utils/
│   └── data_manager.py
│
├── pages_logic/
│
├── screenshots/
│   ├── dashboard_overview.png
│   └── quality_signoff.png
│
└── .venv/
```

---

# Installation

Clone the repository

```bash
git clone https://github.com/anushkapundir465-maker/PlaceMux-Task10-Matching-Quality-Signoff.git
```

Move into the project

```bash
cd PlaceMux-Task10-Matching-Quality-Signoff
```

Create Virtual Environment

```bash
python -m venv .venv
```

Activate Virtual Environment

Windows

```bash
.venv\Scripts\activate
```

Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running the Project

Run the application using

```bash
python -m streamlit run app.py
```

The dashboard will be available at

```
http://localhost:8501
```

---

# Live Dashboard Verification

The dashboard has been tested successfully.

Verified Modules

- Executive Dashboard
- Payment Monitoring
- Matching Quality
- Monetization Impact
- Revenue Lift
- Data Validation
- Quality Sign-off
- Export Reports

---

# Dashboard Preview

## Dashboard Overview

![Dashboard](screenshots/dashboard_overview.png)

## Quality Sign-off

![Quality](screenshots/quality_signoff.png)

---

# Payment Monitoring

The dashboard provides

- Successful Payments
- Failed Payments
- Pending Payments
- Refunded Payments
- Payment Distribution
- Percentage Analysis

---

# Matching Quality

The dashboard evaluates

- Accuracy
- Precision
- Recall
- F1 Score
- Match Success Rate
- Confusion Matrix

---

# Monetization Impact

The application compares

- Revenue Before Monetization
- Revenue After Monetization
- Revenue Lift Percentage

This ensures monetization changes do not negatively impact matching quality.

---

# Data Validation

The application automatically performs

- Duplicate Record Removal
- Missing Value Handling
- Invalid Record Detection
- Timestamp Validation
- Numeric Validation
- Data Quality Score Calculation

---

# Edge Case Handling

The application gracefully handles

- Empty CSV Files
- Missing Values
- Duplicate Records
- Invalid Dates
- Invalid Numeric Values
- Failed Payments
- Refund Transactions
- Negative Revenue
- CSV Upload Failure
- Automatic Fallback to Sample Data

---

# Export Features

The application allows exporting

- KPI Report
- Cleaned Transactions
- Matching Results

---

# Business Use Cases

- Matching Quality Validation
- Revenue Impact Analysis
- Production Sign-off
- Payment Monitoring
- Stakeholder Reporting
- Marketplace Performance Tracking

---

# Scalability

The application is designed for scalability using

- Streamlit Cache
- Vectorized Pandas Operations
- Modular Architecture

For production deployment, the dashboard can be integrated with

- PostgreSQL
- Snowflake
- BigQuery
- AWS S3
- Azure Blob Storage

---

# Future Improvements

- User Authentication
- Role-Based Access Control
- Live Database Integration
- Real-Time Dashboard Updates
- Automated Report Scheduling
- Machine Learning Based Quality Prediction

---

# Project Status

**Status:** Completed

The dashboard has been tested successfully with

- Generated Sample Data
- Uploaded CSV Files

All modules execute successfully without runtime errors.

---

# Author

**Anushka Pundir**

PlaceMux Internship – Phase 2 Task 10