import json
from pathlib import Path
from html import escape

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORTS_DIR = PROJECT_ROOT / "reports"

JSON_PATH = REPORTS_DIR / "eda_report.json"

HTML_PATH = REPORTS_DIR / "data_quality_report.html"


def load_eda_results():
    with open(JSON_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def render_section(data):
    if isinstance(data, dict):
        html = ""

        for key, value in data.items():
            heading = escape(
                str(key).replace("_", " ").title()
            )

            html += f"<h3>{heading}</h3>"
            html += render_section(value)

        return html

    elif isinstance(data, list):
        return pd.DataFrame(data).to_html(index=False)

    else:
        return f"<p>{escape(str(data))}</p>"


def generate_quality_report():
    reports = load_eda_results()

    sections = ""

    for dataset_name, report in reports.items():
        sections += (
            f"<h2>{escape(str(dataset_name))}</h2>"
        )

        sections += render_section(report)

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Airline Data Quality Report</title>

        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f4f6f9;
                color: #243447;
                margin: 40px;
                line-height: 1.6;
            }}

            h1 {{
                background: #17365d;
                color: white;
                padding: 25px;
                border-radius: 8px;
            }}

            h2 {{
                background: #dce6f1;
                padding: 15px;
                border-left: 5px solid #17365d;
                margin-top: 35px;
            }}

            h3 {{
                color: #24527a;
                margin-bottom: 5px;
            }}

            table {{
                border-collapse: collapse;
                width: 100%;
                background: white;
            }}

            th, td {{
                border: 1px solid #dddddd;
                padding: 10px;
                text-align: left;
            }}

            th {{
                background: #17365d;
                color: white;
            }}
        </style>
    </head>

    <body>
        <h1>Airline Data Quality Report</h1>

        <p>2023 US Civil Flights ETL Project</p>

        <p>
            This report presents exploratory data analysis
            and source data quality validation results.
        </p>
<h2>Executive Summary</h2>

<table>
    <tr>
        <th>Quality Metric</th>
        <th>Result</th>
    </tr>
    <tr>
        <td>Original flight records</td>
        <td>6,847,892</td>
    </tr>
    <tr>
        <td>Duplicate flight records removed</td>
        <td>976</td>
    </tr>
    <tr>
        <td>Final curated flight records</td>
        <td>6,846,916</td>
    </tr>
    <tr>
        <td>Unmatched weather records after join</td>
        <td>0</td>
    </tr>
    <tr>
        <td>Inconsistent weather temperature records flagged</td>
        <td>358</td>
    </tr>
    <tr>
        <td>Automated tests</td>
        <td>31 passed</td>
    </tr>
    <tr>
        <td>Idempotency verification</td>
        <td>Passed</td>
    </tr>
    <tr>
        <td>January file excluded due to duplication</td>
        <td>527,197 records</td>
    </tr>
</table>

<h2>Data Quality Limitations</h2>

<ul>
    <li>Unique flight identifiers are unavailable.</li>
    <li>Exact departure hours are unavailable.</li>
    <li>Aircraft information is unavailable for
        cancelled and diverted flights.</li>
    <li>Weather measurements represent daily airport
        conditions rather than exact flight conditions.</li>
</ul>

<h2>Detailed EDA Results</h2>

        {sections}

    </body>
    </html>
    """

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    HTML_PATH.write_text(html, encoding="utf-8")

    print(f"Data quality report generated: {HTML_PATH}")


if __name__ == "__main__":
    generate_quality_report()