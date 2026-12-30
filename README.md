# Fashion Product ETL Pipeline

A Python-based Extract, Transform, and Load (ETL) pipeline
for collecting, cleaning, and storing fashion product data
from the Fashion Studio practice catalog.

This project was originally developed as a final submission
for Dicoding's Belajar Fundamental Pemrosesan Data course
and independently improved as a data engineering portfolio project.

## Project Overview

The pipeline extracts product information from 50 web pages,
transforms raw records into structured and validated data,
and loads the results into three different storage destinations.

## ETL Workflow

```mermaid
flowchart TD
    A[Fashion Studio] --> B[Extract]
    B --> C[Transform]
    C --> D[Load]
    D --> E[CSV]
    D --> F[PostgreSQL]
    D --> G[Google Sheets]
```

## Features

- Automated web scraping across 50 pages
- Modular ETL architecture
- Data cleaning and validation
- Duplicate and missing value removal
- USD to IDR currency conversion using a fixed exercise rate
- UTC extraction timestamps
- CSV file export
- PostgreSQL database integration
- Google Sheets API integration
- OAuth 2.0 and Service Account authentication support
- Error handling and request retries
- Automated unit testing and coverage reporting

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12.10 | Programming language |
| Requests | HTTP requests |
| Beautiful Soup | HTML parsing |
| Pandas | Data transformation |
| Psycopg | PostgreSQL integration |
| Gspread | Google Sheets integration |
| OAuth 2.0 | Google authentication |
| Pytest | Unit testing |
| Pytest-cov | Code coverage |

## Pipeline Results

Based on the local integration tests conducted on
December 30, 2026:

| Metric | Result |
|---|---:|
| Pages extracted | 50 |
| Raw records | 1,000 |
| Valid records | 867 |
| Removed records | 133 |
| Data retention rate | 86.7% |
| Output columns | 7 |
| Missing values in CSV | 0 |
| Duplicate product records in CSV | 0 |

### Storage Integration

| Destination | Records | Status |
|---|---:|---|
| CSV | 867 | Passed |
| PostgreSQL | 867 | Passed |
| Google Sheets | 867 | Passed |

### Unit Testing

- Total tests: 33
- Passed tests: 33
- Failed tests: 0
- Statement coverage: 92.17%
- Minimum coverage requirement: 80%
- Test execution time: 2.20 seconds

## Project Structure

```text
fashion-product-etl/
├── tests/
│   ├── test_extract.py
│   ├── test_load.py
│   ├── test_pipeline.py
│   └── test_transform.py
├── utils/
│   ├── __init__.py
│   ├── errors.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   ├── load_postgres.py
│   └── load_sheets.py
├── main.py
├── requirements.txt
├── README.md
├── PANDUAN.md
└── .gitignore
```

## Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the default ETL pipeline with CSV output:

```bash
python main.py
```

Run the pipeline with PostgreSQL:

```bash
python main.py --postgres
```

Run the pipeline with all three storage destinations:

```bash
python main.py --postgres --sheets
```

Configure database credentials and Google authentication
before using optional storage destinations.

See [PANDUAN.md](PANDUAN.md) for detailed Windows setup
and execution instructions.

## Run Tests

```bash
python -m pytest tests -q --cov=utils --cov=main --cov-report=term-missing --cov-fail-under=80
```

## Notes

- Product data is obtained from the Fashion Studio
  educational practice catalog.
- The currency conversion rate is fixed at IDR 16,000 per USD.
- Output record counts may change if the source data changes.
- Storage destinations are updated separately.
- Credentials and generated output files are excluded
  from version control.
- This independent revision has not been graded by Dicoding.

## Author

Gilbert Christian Rumtotmey

Informatics Student  
Universitas Pembangunan Nasional "Veteran" Jawa Timur
