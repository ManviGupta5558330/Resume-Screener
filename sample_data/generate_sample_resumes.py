"""
Generates a handful of sample resume PDFs in sample_data/resumes/ so you can
test the full pipeline immediately after setup, without needing real resumes.

Run with: python sample_data/generate_sample_resumes.py
"""

import os

import fitz  # PyMuPDF

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "resumes")

RESUMES = {
    "strong_match_priya_sharma.txt": """
Priya Sharma
Data Analyst | priya.sharma@email.com | +91-98765-43210

SUMMARY
Data Analyst with 3 years of experience turning raw data into business insights.
Strong background in SQL, Python, and dashboarding for marketing and product teams.

EXPERIENCE
Data Analyst, RetailTech Inc. (2023 - Present)
- Wrote complex SQL queries against PostgreSQL to build weekly revenue reports
- Built and maintained 12+ Tableau dashboards used by leadership weekly
- Used Python (Pandas, NumPy) to clean and analyze customer behavior datasets
- Ran A/B tests on checkout flow, improving conversion by 8%
- Presented quarterly findings to non-technical stakeholders

Junior Data Analyst, MarketPulse (2021 - 2023)
- Supported SQL-based ETL pipelines for the marketing analytics team
- Built Power BI reports tracking campaign performance
- Applied basic statistical methods to identify seasonal trends

SKILLS
SQL, Python, Pandas, NumPy, Tableau, Power BI, A/B Testing, Statistics, Git

EDUCATION
B.Sc. Statistics, University of Delhi (2021)
""",
    "partial_match_arjun_mehta.txt": """
Arjun Mehta
Software Engineer | arjun.mehta@email.com | +91-91234-56789

SUMMARY
Backend software engineer with 4 years of experience building APIs and services.
Some exposure to data work but primarily focused on backend infrastructure.

EXPERIENCE
Backend Engineer, CloudStack Solutions (2022 - Present)
- Built REST APIs in Python (Flask) and Node.js
- Wrote SQL queries for internal reporting tools
- Maintained CI/CD pipelines using GitHub Actions
- Occasionally pulled data for ad-hoc reports using SQL

Software Engineer, AppWorks (2020 - 2022)
- Developed microservices in Java and Python
- Worked with PostgreSQL and Redis
- Participated in on-call rotation for production systems

SKILLS
Python, Java, SQL, Flask, Node.js, Docker, Git, PostgreSQL, Redis

EDUCATION
B.Tech Computer Science, IIT Roorkee (2020)
""",
    "weak_match_rahul_verma.txt": """
Rahul Verma
Graphic Designer | rahul.verma@email.com | +91-99887-66554

SUMMARY
Creative graphic designer with 5 years of experience in branding and digital design.

EXPERIENCE
Senior Graphic Designer, CreativeHub Agency (2021 - Present)
- Designed branding materials, social media graphics, and marketing collateral
- Used Adobe Photoshop, Illustrator, and Figma daily
- Collaborated with marketing team on campaign visuals
- Managed a small team of junior designers

Graphic Designer, PixelStudio (2019 - 2021)
- Created print and digital design assets for client campaigns
- Built brand guidelines for 10+ small business clients

SKILLS
Adobe Photoshop, Illustrator, Figma, InDesign, Branding, Typography

EDUCATION
B.Des Visual Communication, NID Ahmedabad (2019)
""",
}


def make_pdf(text: str, output_path: str) -> None:
    doc = fitz.open()
    page = doc.new_page()
    rect = fitz.Rect(50, 50, 545, 792)
    page.insert_textbox(rect, text.strip(), fontsize=11, fontname="helv")
    doc.save(output_path)
    doc.close()


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for filename, text in RESUMES.items():
        pdf_name = filename.replace(".txt", ".pdf")
        output_path = os.path.join(OUTPUT_DIR, pdf_name)
        make_pdf(text, output_path)
        print(f"Created {output_path}")
    print("\nDone. Upload these PDFs in the app along with sample_job_description.txt to test the pipeline.")


if __name__ == "__main__":
    main()
