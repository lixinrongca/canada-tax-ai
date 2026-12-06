from dataclasses import dataclass, field
from typing import Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


TEAL_BG = colors.HexColor("#E8F0EE")
BLACK   = colors.black
WHITE   = colors.white
GREEN   = colors.HexColor("#2E7D32")
ORANGE  = colors.HexColor("#E65100")


@dataclass
class TaxResult:
    sin:  str = ""
    year: str = ""
    total_income:               float = 0.0
    net_income:                 float = 0.0
    taxable_income:             float = 0.0
    grossed_up_dividends:       float = 0.0
    federal_tax_before_credits: float = 0.0
    provincial_tax:             float = 0.0
    combined_tax:               float = 0.0
    federal_basic_personal_credit:    float = 0.0
    federal_cpp_credit:               float = 0.0
    federal_ei_credit:                float = 0.0
    federal_medical_credit:           float = 0.0
    federal_donation_credit:          float = 0.0
    federal_tuition_credit:           float = 0.0
    federal_dividend_credit:          float = 0.0
    total_federal_credits:            float = 0.0
    provincial_basic_personal_credit: float = 0.0
    total_provincial_credits:         float = 0.0
    net_federal_tax:            float = 0.0
    net_provincial_tax:         float = 0.0
    total_payable:              float = 0.0
    total_credits_and_payments: float = 0.0
    balance_owing:              float = 0.0
    notes: list = field(default_factory=list)


from dataclasses import dataclass, field as dc_field
from typing import List, Dict, Optional
import re


@dataclass
class UserProfile:
    """Mirrors your project's pydantic UserProfile (plain dataclass here, no pydantic dependency needed for this script)."""
    last_name:      str = ""
    first_name:     str = ""
    phone_number:   str = ""
    date_of_birth:  str = ""
    address:        str = ""
    marital_status: str = ""
    dependents:     List[Dict] = dc_field(default_factory=list)
    sin:            str = ""
    province:       str = ""
    language:       str = ""

    # Optional spouse info (used for T1 page 1, not part of original schema)
    spouse_first_name: Optional[str] = None
    spouse_sin:         Optional[str] = None
    spouse_net_income:  float = 0.0


def parse_address(address: str) -> tuple[str, str, str]:
    """
    Best-effort split of free-text address into (street, city, postal_code).
    e.g. "214-43 Weatherstone PL winnipeg MB R2J2S9" -> ("214-43 Weatherstone PL", "Winnipeg", "R2J 2S9")
    """
    addr = address.replace("(Verified)", "").strip()

    # Postal code: with or without space, allow no-space variant
    postal_match = re.search(r"[A-Za-z]\d[A-Za-z]\s?\d[A-Za-z]\d", addr)
    postal_code  = ""
    if postal_match:
        raw = postal_match.group(0).upper().replace(" ", "")
        postal_code = f"{raw[:3]} {raw[3:]}"
        addr = addr[:postal_match.start()].strip()

    # Strip trailing province code (2 letters)
    addr = re.sub(r"\s+[A-Za-z]{2}\s*$", "", addr).strip()

    if "," in addr:
        street, city = addr.rsplit(",", 1)
    else:
        parts = addr.split()
        street = " ".join(parts[:-1]) if len(parts) > 1 else addr
        city   = parts[-1] if len(parts) > 1 else ""

    return street.strip(), city.strip().title(), postal_code


MARITAL_MAP = {
    "married":    1,
    "common-law": 2,
    "widowed":    3,
    "divorced":   4,
    "separated":  5,
    "single":     6,
}


def generate_t1_condensed_pdf(info: UserProfile, tax_result: TaxResult, output_path: str = "t1_condensed.pdf"):
    """Generate a CRA T1 GENERAL - CONDENSED style PDF (identification page + KFS summary)."""

    street, city, postal_code = parse_address(info.address)

    def fmt(v: float) -> str:
        sign = "-" if v < 0 else ""
        return f"{sign}${abs(v):,.2f}"

    def mask_sin(sin: str) -> str:
        clean = (sin or "").replace(" ", "").replace("-", "")
        return f"XXX XXX {clean[-3:]}" if len(clean) == 9 else sin

    c = canvas.Canvas(output_path, pagesize=letter)
    W, H = letter

    def box(x, y, w, h, fill=None, stroke=BLACK, lw=0.75, draw_stroke=True):
        if fill:
            c.setFillColor(fill)
            c.rect(x, y, w, h, fill=1, stroke=0)
        if draw_stroke:
            c.setStrokeColor(stroke)
            c.setLineWidth(lw)
            c.rect(x, y, w, h, fill=0, stroke=1)

    def text(s, x, y, size=8, bold=False, color=BLACK, align="left"):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        if align == "right":
            c.drawRightString(x, y, s)
        elif align == "center":
            c.drawCentredString(x, y, s)
        else:
            c.drawString(x, y, s)

    # ════════════════════════════════════════════════════════════════════
    # PAGE 1 — Identification
    # ════════════════════════════════════════════════════════════════════

    box(0, H - 0.9*inch, W, 0.9*inch, fill=TEAL_BG, draw_stroke=False)
    text("Canada Revenue Agency   Agence du revenu du Canada", 0.5*inch, H - 0.35*inch, size=10, bold=True)
    text("T1 GENERAL - CONDENSED 2024", W - 0.5*inch, H - 0.3*inch, size=11, bold=True, align="right")
    text("Income Tax and Benefit Return", W/2, H - 0.6*inch, size=13, bold=True, align="center")
    text("Protected B when completed", W - 0.5*inch, H - 0.78*inch, size=8, align="right")

    y = H - 1.2*inch
    text("Step 1 - Identification and other information", 0.5*inch, y, size=10, bold=True)
    y -= 0.05*inch

    id_box_h = 1.6*inch
    box(0.5*inch, y - id_box_h, 4.6*inch, id_box_h, fill=TEAL_BG, draw_stroke=False)
    iy = y - 0.2*inch
    text("Identification", 0.6*inch, iy, size=8, bold=True)
    iy -= 0.18*inch
    text("First name", 0.6*inch, iy, size=7)
    text("Last name", 2.6*inch, iy, size=7)
    iy -= 0.13*inch
    text(info.first_name.upper(), 0.6*inch, iy, size=9, bold=True)
    text(info.last_name.upper(),  2.6*inch, iy, size=9, bold=True)
    iy -= 0.2*inch
    text("Mailing address", 0.6*inch, iy, size=7)
    iy -= 0.13*inch
    text(street, 0.6*inch, iy, size=9, bold=True)
    iy -= 0.2*inch
    text("City", 0.6*inch, iy, size=7)
    text("Prov.", 2.6*inch, iy, size=7)
    text("Postal code", 3.3*inch, iy, size=7)
    iy -= 0.13*inch
    text(city, 0.6*inch, iy, size=9, bold=True)
    text(info.province, 2.6*inch, iy, size=9, bold=True)
    text(postal_code, 3.3*inch, iy, size=9, bold=True)

    box(5.2*inch, y - id_box_h, 1.6*inch, id_box_h, fill=TEAL_BG, draw_stroke=False)
    iy = y - 0.2*inch
    text("Social insurance", 5.3*inch, iy, size=7)
    iy -= 0.1*inch
    text("number (SIN)", 5.3*inch, iy, size=7)
    iy -= 0.16*inch
    text(info.sin, 5.3*inch, iy, size=9, bold=True)
    iy -= 0.22*inch
    text("Date of birth", 5.3*inch, iy, size=7)
    iy -= 0.1*inch
    text("(YYYY MM DD)", 5.3*inch, iy, size=7)
    iy -= 0.16*inch
    text(info.date_of_birth.replace("-", " "), 5.3*inch, iy, size=9, bold=True)

    box(6.9*inch, y - id_box_h, 1.6*inch, id_box_h, fill=TEAL_BG, draw_stroke=False)
    iy = y - 0.2*inch
    text("Marital status:", 7.0*inch, iy, size=7, bold=True)
    iy -= 0.16*inch
    for label_text, code in MARITAL_MAP.items():
        marker = "[X]" if info.marital_status == label_text else "[ ]"
        text(f"{marker} {code} {label_text.title()}", 7.0*inch, iy, size=7)
        iy -= 0.13*inch

    y -= id_box_h + 0.15*inch

    res_h = 0.55*inch
    box(0.5*inch, y - res_h, 8.0*inch, res_h, fill=TEAL_BG, draw_stroke=False)
    text("Your province or territory of residence on December 31, 2024:", 0.6*inch, y - 0.18*inch, size=7)
    text(info.province, 0.6*inch, y - 0.35*inch, size=10, bold=True)
    y -= res_h + 0.15*inch

    if info.spouse_first_name:
        sp_h = 0.55*inch
        box(0.5*inch, y - sp_h, 8.0*inch, sp_h, fill=TEAL_BG, draw_stroke=False)
        text("Spouse's or common-law partner's information", 0.6*inch, y - 0.16*inch, size=8, bold=True)
        text(f"First name: {info.spouse_first_name.upper()}", 0.6*inch, y - 0.34*inch, size=9)
        text(f"SIN: {info.spouse_sin}", 3.0*inch, y - 0.34*inch, size=9)
        text(f"Net income (line 23600): {fmt(info.spouse_net_income)}", 5.2*inch, y - 0.34*inch, size=9)
        y -= sp_h + 0.15*inch

    text("T1 Condensed - Generated by Canada Tax AI", 0.5*inch, 0.4*inch, size=7, color=colors.gray)
    c.showPage()

    # ════════════════════════════════════════════════════════════════════
    # PAGE 2 — T1-KFS (Keying Field Summary)
    # ════════════════════════════════════════════════════════════════════

    box(0, H - 0.7*inch, W, 0.7*inch, fill=TEAL_BG, draw_stroke=False)
    text("T1-2024", 0.5*inch, H - 0.4*inch, size=11, bold=True)
    text("T1-KFS (Keying Field Summary)", W/2, H - 0.4*inch, size=12, bold=True, align="center")
    text("Protected B when completed", W - 0.5*inch, H - 0.25*inch, size=8, align="right")

    y = H - 1.0*inch

    def kfs_row(line_no, label_text, amount, y, highlight=False, bold=False):
        h = 0.22*inch
        bg = TEAL_BG if highlight else WHITE
        box(0.5*inch, y - h, 7.5*inch, h, fill=bg, draw_stroke=False)
        text(label_text, 0.6*inch, y - h + 0.06*inch, size=9, bold=bold)
        text(str(line_no), 6.1*inch, y - h + 0.06*inch, size=9, bold=True)
        text(fmt(amount), 7.9*inch, y - h + 0.06*inch, size=9, bold=True, align="right")
        return y - h

    text("Total Income", 0.5*inch, y, size=9, bold=True)
    y -= 0.05*inch
    y = kfs_row(15000, "Total income", tax_result.total_income, y, highlight=True, bold=True)
    y -= 0.15*inch

    text("Net income", 0.5*inch, y, size=9, bold=True)
    y -= 0.05*inch
    y = kfs_row(23600, "Net income", tax_result.net_income, y, highlight=True, bold=True)
    y -= 0.15*inch

    text("Taxable income", 0.5*inch, y, size=9, bold=True)
    y -= 0.05*inch
    y = kfs_row(26000, "Taxable income", tax_result.taxable_income, y, highlight=True, bold=True)
    y -= 0.2*inch

    text("Federal tax", 0.5*inch, y, size=10, bold=True)
    y -= 0.05*inch
    text("Part A - Federal non-refundable tax credits", 0.5*inch, y, size=9, bold=True)
    y -= 0.05*inch
    basic_personal_gross = tax_result.federal_basic_personal_credit / 0.15 if tax_result.federal_basic_personal_credit else 0.0
    y = kfs_row(30000, "Basic personal amount",                  basic_personal_gross, y)
    y = kfs_row(33500, "Non-refundable credit (15%)",            tax_result.total_federal_credits, y)
    y = kfs_row(33800, "Net non-refundable credit",              tax_result.total_federal_credits, y)
    y = kfs_row(35000, "Total federal non-refundable tax credits", tax_result.total_federal_credits, y, highlight=True, bold=True)
    y -= 0.2*inch

    y = kfs_row(40427, "Federal tax (Schedule 1)", tax_result.federal_tax_before_credits, y)
    y -= 0.2*inch

    text("Provincial / territorial tax", 0.5*inch, y, size=9, bold=True)
    y -= 0.05*inch
    y = kfs_row(58040, "Provincial basic personal amount", tax_result.provincial_basic_personal_credit, y)
    y = kfs_row(42800, "Provincial or territorial tax",     tax_result.net_provincial_tax, y)
    y -= 0.2*inch

    y = kfs_row(43500, "Total payable", tax_result.total_payable, y, highlight=True, bold=True)
    y = kfs_row(43700, "Total income tax deducted", tax_result.total_credits_and_payments, y)
    y -= 0.05*inch

    is_refund     = tax_result.balance_owing < 0
    banner_color  = GREEN if is_refund else ORANGE
    banner_label  = "Refund" if is_refund else "Balance owing"
    y -= 0.15*inch
    box(0.5*inch, y - 0.45*inch, 7.5*inch, 0.45*inch, fill=banner_color, draw_stroke=False)
    text(f"{banner_label}  (line 48400 / 48500)", 0.6*inch, y - 0.2*inch, size=11, bold=True, color=WHITE)
    text(f"${abs(tax_result.balance_owing):,.2f}", 7.9*inch, y - 0.2*inch, size=16, bold=True, color=WHITE, align="right")
    y -= 0.6*inch

    if tax_result.notes:
        text("Notes", 0.5*inch, y, size=9, bold=True)
        y -= 0.18*inch
        for note in tax_result.notes:
            text(f"- {note}", 0.6*inch, y, size=8, color=colors.HexColor("#444444"))
            y -= 0.16*inch

    text(f"SIN: {mask_sin(info.sin)}   |   Tax Year: {tax_result.year}   |   Generated by Canada Tax AI",
         0.5*inch, 0.4*inch, size=7, color=colors.gray)

    c.save()
    print(f"PDF generated: {output_path}")
    return output_path


if __name__ == "__main__":
    info = UserProfile(
        first_name="Li", last_name="Zhang",
        address="214-43 Weatherstone PL winnipeg MB R2J 2S9",
        sin="975 342 619", date_of_birth="1984-07-23", marital_status="married",
        province="MB", language="english",
        dependents=[{"name": "Xingyi Li", "date_of_birth": "2016", "relationship": "Child"}],
        spouse_first_name="Xinrong", spouse_sin="961 653 359", spouse_net_income=56345.00,
    )

    result = TaxResult(
        sin=info.sin, year="2024",
        total_federal_credits=1159.00,
        total_credits_and_payments=525.00,
        balance_owing=-525.00,
        notes=[
            "Total income is $0 - no T4/T5 income reported this year.",
            "Provincial credits (Form 428) generated a $525 refund (line 48400).",
            "Eligible dependant (child, born 2016) claimed on line 30400 ($3,861.89).",
        ]
    )

    generate_t1_condensed_pdf(info, result, "/mnt/user-data/outputs/t1_condensed.pdf")
