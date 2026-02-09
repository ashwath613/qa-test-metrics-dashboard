# QA Test Metrics Dashboard

This project is a lightweight internal dashboard built to automate test execution metrics reporting.

In many teams, QA metrics are tracked manually in spreadsheets, which makes it difficult to get quick insights into test health. This tool allows a tester or engineer to upload a CSV file containing test results and instantly view key metrics on a dashboard.

The goal of this project was to build something simple, realistic, and explainable — similar to an internal engineering tool rather than a large production system.

## Features

- Upload CSV test execution report  
- Automatic metric calculation  
- Pass rate and fail rate tracking  
- Defect density calculation  
- Execution efficiency measurement  
- Module-wise analysis  
- Clean dashboard UI with charts  
- Download report as CSV  
- Download report as PDF  

## Tech Stack

- Python (Flask)
- Pandas
- HTML, CSS, JavaScript
- Chart.js
- ReportLab (PDF export)

## How it works

1. User uploads a CSV file exported from a test tool
2. Flask backend cleans and validates the data
3. Metrics are calculated using deterministic formulas
4. Results are sent back as JSON
5. Dashboard updates charts and insights
6. User can export results as CSV or PDF



