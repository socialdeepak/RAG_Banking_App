from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont


OUTPUT_DIR = Path(__file__).resolve().parent / "raw" / "pdf"
OUTPUT_PATH = OUTPUT_DIR / "education_loan_grade_based_interest_policy.pdf"
CHART_PATH = OUTPUT_DIR / "education_loan_grade_rate_chart.png"

BANDS = [
    ("A", "95.0%-100%", 8.90, "Excellent"),
    ("B", "90.0%-94.99%", 9.25, "Very good"),
    ("C", "80.0%-89.99%", 9.50, "Good"),
    ("D", "75.0%-79.99%", 9.75, "Standard"),
    ("E", "60.0%-74.99%", 10.25, "Enhanced review"),
]


def create_chart():
    width, height = 900, 420
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    title_font = ImageFont.truetype("arial.ttf", 32)
    label_font = ImageFont.truetype("arial.ttf", 20)

    draw.text((50, 25), "Education loan interest-rate bands", fill="#17324D", font=title_font)
    chart_left, chart_top = 180, 100
    chart_width, chart_height = 660, 250

    draw.line((chart_left, chart_top, chart_left, chart_top + chart_height), fill="#6B7280", width=3)
    draw.line((chart_left, chart_top + chart_height, chart_left + chart_width, chart_top + chart_height), fill="#6B7280", width=3)

    colors = ["#1D4ED8", "#2563EB", "#0F766E", "#CA8A04", "#C2410C"]
    bar_width = 95
    gap = 34

    for index, (category, grade_range, rate, description) in enumerate(BANDS):
        x0 = chart_left + 45 + index * (bar_width + gap)
        scaled_height = int((rate - 8.0) * 90)
        y0 = chart_top + chart_height - scaled_height
        x1 = x0 + bar_width
        y1 = chart_top + chart_height

        draw.rectangle((x0, y0, x1, y1), fill=colors[index])
        draw.text((x0 + 25, y0 - 35), f"{rate:.2f}%", fill="#111827", font=label_font)
        draw.text((x0 + 28, y1 + 12), f"Cat {category}", fill="#111827", font=label_font)
        draw.text((x0 - 8, y1 + 42), grade_range, fill="#374151", font=label_font)

    draw.text((chart_left, chart_top - 45), "Illustrative synthetic policy", fill="#6B7280", font=label_font)
    image.save(CHART_PATH)


def rgb(red, green, blue):
    return (red / 255, green / 255, blue / 255)


def insert_wrapped_text(page, text, x, y, width, size=10, color=rgb(25, 42, 70), line_height=14):
    for paragraph in text.split("\n"):
        words = paragraph.split()
        lines = []
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if fitz.get_text_length(candidate, fontname="helv", fontsize=size) <= width:
                line = candidate
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)

        for line in lines:
            page.insert_text((x, y), line, fontsize=size, fontname="helv", color=color)
            y += line_height
        y += 5
    return y


def add_header(page, title, section):
    page.draw_rect(fitz.Rect(0, 0, 612, 78), color=None, fill=rgb(18, 52, 86))
    page.insert_text((42, 42), title, fontsize=20, fontname="hebo", color=rgb(255, 255, 255))
    page.insert_text((42, 64), section, fontsize=9, fontname="helv", color=rgb(210, 225, 242))


def add_footer(page, page_number):
    page.insert_text((42, 785), "Synthetic education-loan policy for demonstration and training use", fontsize=8, fontname="helv", color=rgb(100, 112, 125))
    page.insert_text((540, 785), f"Page {page_number}", fontsize=8, fontname="helv", color=rgb(100, 112, 125))


def create_pdf():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    create_chart()

    document = fitz.open()

    page = document.new_page(width=612, height=842)
    add_header(page, "Education Loan Grade Policy", "12th-grade category and interest-rate guide")
    y = insert_wrapped_text(page,
        "SYNTHETIC POLICY DOCUMENT\n"
        "This document defines an illustrative education-loan pricing framework. It is not a bank offer or a current real-world tariff. "
        "The interest rate is linked to the applicant's 12th-grade percentage, academic category, course, institution, and credit profile.",
        42, 118, 528, size=11, line_height=16)

    y = insert_wrapped_text(page,
        "How the 12th-grade category is determined\n"
        "Use the highest recognized 12th-grade percentage reported by the applicant and verified by the bank. Scores must be between 0% and 100%. "
        "The standard category is assigned from the table below. A co-applicant review may change the final approved rate.",
        42, y + 18, 528, size=11, line_height=16)

    table_top = y + 16
    columns = [42, 102, 250, 340, 490]
    headers = ["Category", "12th grade", "Interest rate", "Treatment"]
    for index, header in enumerate(headers):
        right = columns[index + 1]
        page.draw_rect(fitz.Rect(columns[index], table_top, right, table_top + 28), color=rgb(100, 116, 139), fill=rgb(232, 238, 246))
        page.insert_text((columns[index] + 8, table_top + 18), header, fontsize=9, fontname="hebo", color=rgb(25, 42, 70))

    row_top = table_top + 28
    for row_index, (category, grade_range, rate, treatment) in enumerate(BANDS):
        values = [category, grade_range, f"{rate:.2f}% p.a.", treatment]
        for index, value in enumerate(values):
            right = columns[index + 1]
            fill = rgb(248, 250, 252) if row_index % 2 == 0 else rgb(238, 244, 248)
            page.draw_rect(fitz.Rect(columns[index], row_top, right, row_top + 34), color=rgb(190, 200, 210), fill=fill)
            page.insert_text((columns[index] + 8, row_top + 21), value, fontsize=9, fontname="helv", color=rgb(25, 42, 70))
        row_top += 34

    page.insert_image(fitz.Rect(42, row_top + 24, 570, 735), filename=str(CHART_PATH))
    add_footer(page, 1)

    page = document.new_page(width=612, height=842)
    add_header(page, "Eligibility and Pricing Rules", "Education loan underwriting guide")
    y = insert_wrapped_text(page,
        "Base eligibility\n"
        "1. Applicant must have passed or be appearing for 12th grade.\n"
        "2. The applicant must have an admission or offer letter for a recognized higher-education course.\n"
        "3. A co-applicant with verifiable income is required for loans above INR 2.5 lakh.\n"
        "4. Applicants below 60% in 12th grade are outside standard approval bands and require credit committee review.",
        42, 118, 528, size=11, line_height=16)

    y = insert_wrapped_text(page,
        "Category adjustments\n"
        "Category A: no standard 12th-grade grade-margin adjustment.\n"
        "Category B: no standard 12th-grade adjustment.\n"
        "Category C: no standard 12th-grade adjustment.\n"
        "Category D: add 0.25 percentage points for an unsecured loan when no collateral is available.\n"
        "Category E: add 0.50 percentage points and require an additional co-applicant review.",
        42, y + 20, 528, size=11, line_height=16)

    y = insert_wrapped_text(page,
        "Additional pricing factors\n"
        "Institution and course tier: approved domestic and international institutions may receive an adjustment of 0.25 to 0.75 percentage points.\n"
        "Collateral: eligible collateral may reduce the approved rate by up to 0.50 percentage points.\n"
        "Credit score: a co-applicant credit score below 700 may add 0.50 percentage points.\n"
        "Loan amount: the final rate is approved after assessing income, repayment capacity, and tuition cost.",
        42, y + 20, 528, size=11, line_height=16)

    page.draw_rect(fitz.Rect(42, y + 24, 570, y + 130), color=rgb(45, 119, 165), fill=rgb(234, 244, 250))
    page.insert_text((58, y + 48), "Example calculation", fontsize=12, fontname="hebo", color=rgb(18, 52, 86))
    insert_wrapped_text(page,
        "A customer with 92% in 12th grade falls in Category B and starts at 9.25% p.a. If the institution is approved and "
        "collateral is available, a 0.25-point collateral benefit may produce an illustrative final rate of 9.00% p.a.",
        58, y + 72, 490, size=10, line_height=14)
    add_footer(page, 2)

    page = document.new_page(width=612, height=842)
    add_header(page, "Application and Support Checklist", "Education loan process")

    y = insert_wrapped_text(page,
        "Documents checklist\n"
        "- 12th-grade mark sheet and passing certificate\n"
        "- Admission or offer letter\n"
        "- Course fee schedule\n"
        "- Applicant and co-applicant identity and address proof\n"
        "- Applicant and co-applicant income documents\n"
        "- Bank statements for the most recent six months\n"
        "- Collateral documents, if applicable",
        42, 118, 528, size=11, line_height=18)

    y = insert_wrapped_text(page,
        "Typical process\n"
        "Application -> document verification -> 12th-grade category assignment -> credit assessment -> conditional approval -> agreement -> disbursement",
        42, y + 24, 528, size=11, line_height=16)

    y = insert_wrapped_text(page,
        "Customer questions answered by this policy\n"
        "- How does a 12th-grade score affect the interest rate?\n"
        "- Which category applies to my 12th-grade percentage?\n"
        "- What documents are required?\n"
        "- How is a co-applicant used in the decision?\n"
        "- Which factors can reduce or increase the final approved rate?",
        42, y + 24, 528, size=11, line_height=18)

    page.draw_rect(fitz.Rect(42, y + 26, 570, y + 112), color=rgb(174, 97, 41), fill=rgb(252, 246, 232))
    page.insert_text((58, y + 52), "Important", fontsize=12, fontname="hebo", color=rgb(131, 73, 28))
    insert_wrapped_text(page,
        "Final rates are subject to credit appraisal, policy changes, collateral quality, applicant income, and the institution-course approval list.",
        58, y + 74, 490, size=10, line_height=14)
    add_footer(page, 3)

    document.set_metadata({
        "title": "Education Loan Grade-Based Interest Policy",
        "author": "Banking RAG Synthetic Content",
        "subject": "12th-grade category and interest-rate framework",
        "keywords": "education loan, 12th grade, interest rate, category, synthetic",
    })
    document.save(OUTPUT_PATH)
    document.close()

    return OUTPUT_PATH


if __name__ == "__main__":
    print(create_pdf())
