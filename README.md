# Data Science with Python Analyst Internship

This repository organizes the weekly tasks, research, technical implementation and deliverables completed during the Data Science with Python Analyst Internship.

## Weekly Progress

| Week | Task | Status |
|---|---|---|
| Week 1 | Data Science Orientation & Problem Definition in Beauty & Wellness | Business problem and research proposal prepared |
| Week 2 | Data Identification, Sourcing Strategy & Initial Analysis Planning | Source strategy, source log, data dictionary and EDA plan prepared |
| Week 3 | Data Cleaning and Preprocessing Pipeline Development | Report, runnable cleaning code, synthetic fixture, output audit and tests prepared |
| Week 4 | Exploratory Data Analysis & Feature Engineering | EDA workflow, notebook plan and reusable customer feature builder prepared |
| Week 5 | Predictive Modeling and Algorithm Selection | Baseline classifier comparison, leakage-aware validation protocol, synthetic demo and tests prepared |
| Week 6 | Model Evaluation, Reporting & Business Impact Communication | Synthetic holdout comparison, stakeholder scorecard, business impact scenario, evaluation protocol and tests prepared |

## Project Theme

**Predicting Repeat Purchases in Online Skincare Retail**

The project explores how customer transaction and behavioural event data can support repeat-purchase analysis and customer-retention planning.

## Weekly Project Folders

- [Week 1 — Business problem definition](Week-01-Beauty-Wellness/README.md)
- [Week 2 — Data sourcing strategy](Week-02-Data-Sourcing/README.md)
- [Week 3 — Data cleaning and preprocessing](Week-03-Data-Cleaning/README.md)
- [Week 4 — EDA and feature engineering](Week-04-EDA-Feature-Engineering/README.md)
- [Week 5 — Predictive modeling and algorithm selection](Week-05-Predictive-Modeling/README.md)
- [Week 6 — Model evaluation and business impact](Week-06-Model-Evaluation/README.md)

## Week 3 Technical Implementation

The Week 3 folder includes a Python cleaning pipeline that:
- Validates required columns and preserves source row references.
- Normalizes event labels and identifiers.
- Parses timestamps as UTC and numeric prices.
- Quarantines exact duplicates, invalid timestamps, unsupported event types and missing product IDs with explicit reasons.
- Retains rows with missing customer IDs for event-level use while marking them ineligible for customer-level modeling.
- Flags invalid prices, zero values and price outliers without indiscriminate row deletion.
- Produces clean event rows, quarantined rows and a JSON quality audit.

The synthetic fixture is invented demonstration material only. It is not the real REES46 dataset and must not be described as actual customer data. No real-data quality metrics or model results are claimed.

## Tools and Technologies

- Python, Pandas and NumPy
- Matplotlib and Scikit-learn
- Jupyter Notebook (planned for subsequent analysis)
- Pytest
- Git and GitHub

Install repository-level dependencies using:

```bash
pip install -r requirements.txt
```

Week 3 also has its own `requirements.txt` for the cleaning pipeline and its tests.

## Data and Privacy

Use only public/licensed or otherwise authorized datasets. Keep raw personal or restricted data, API keys, credentials and confidential internship information out of Git. The root `.gitignore` excludes common local data and secret files.

## Author

Yash Gupta
