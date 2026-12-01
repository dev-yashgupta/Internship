# Week 3 — Data Cleaning and Preprocessing Pipeline Development

**Project:** Predicting Repeat Purchases in Online Skincare Retail  
**Internship:** Data Science with Python Analyst Internship

This week converts the Week 1 business problem and Week 2 sourcing strategy into a reproducible event-data cleaning workflow.

## Deliverables

- `report/Week_3_Data_Cleaning_Preprocessing_Pipeline.docx` — detailed internship report (upload the DOCX binary separately if it is not yet present)
- `src/preprocessing.py` — reusable Python cleaning pipeline for REES46-style event CSVs
- `data/synthetic_raw_events.csv` — invented teaching fixture with deliberately introduced quality issues
- `outputs/` — generated synthetic outputs and quality report
- `tests/test_preprocessing.py` — automated tests
- `docs/preprocessing_flowchart.mmd` — editable flowchart source
- `requirements.txt` — Python dependencies

## Data integrity notice

The sample CSV and all outputs in this folder are synthetic demonstration material. They are **not** downloaded REES46 data and do not describe real customers. No real-data cleaning statistics are claimed. Download the preferred dataset under its terms, confirm its schema, and run the pipeline on the approved file before reporting real-world results.

## Setup

Python 3.10+ is recommended.

```bash
cd Week-03-Data-Cleaning
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the synthetic demonstration

```bash
python src/preprocessing.py --input data/synthetic_raw_events.csv --output-dir outputs --synthetic-demo
pytest -q
```

Expected synthetic demonstration accounting:
- Raw rows: 20
- Retained event rows: 16
- Quarantined rows: 4
- Invalid/missing price rows retained with flags: 2
- Price outlier rows flagged, not automatically deleted: 2

These counts validate the demonstration only.

## Run on approved source data

```bash
python src/preprocessing.py --input /path/to/approved_cosmetics_events.csv --output-dir outputs_real
```

Before running on the real source, verify:
1. The published dataset's current terms and permitted use.
2. Actual field names and types in the downloaded file.
3. That event timestamps are UTC or convert them using the documented source timezone.
4. That `user_id` is sufficiently stable for customer-level analysis.
5. The source semantics of purchase events, sessions and product-line events.

Do not put raw personal data, credentials or restricted datasets in Git. Preserve the raw source separately and immutable; commit only files that the licence permits you to redistribute.
