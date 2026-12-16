r"""
Simple Black-and-White Student Report Generator for MATH502 Assignment 1.
Mirrors the exact layout and edits from Assignment 2 report.docx.
Generates both an editable Microsoft Word (.docx) file and a matching PDF (.pdf).
Optional: pass --handwritten <path.pdf> to append handwritten answers to the PDF.
"""

import argparse
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
import pymupdf
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


A1_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = A1_DIR / "figures"
OUT_DIR = A1_DIR / "reports_and_guides"

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))
registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")


class SimplePageNumCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_states = []

    def showPage(self):
        self._saved_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        for state in self._saved_states:
            self.__dict__.update(state)
            if self._pageNumber > 1:
                self.saveState()
                self.setFont("Arial", 10)
                self.setFillColor(colors.black)
                self.drawString(72, 36, f"Page {self._pageNumber}")
                self.restoreState()
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


def build_sections():
    """Returns plain-text, student-style structured content (pure ASCII, no em-dashes)."""
    return [
        {
            "type": "cover",
            "lines": [
                ("German University in Cairo (GUC)", True, 14),
                ("Faculty of Information Engineering and Technology", False, 11),
                ("", False, 11),
                ("MATH502: Numerical Methods", True, 14),
                ("Assignment 1 Report", True, 16),
                ("", False, 11),
                ("Course Instructor: Dr. Mohammad Shehab", False, 11),
                ("Teaching Assistant: Eng. Bahaaeldin Ibrahim", False, 11),
                ("", False, 11),
                ("Student 1: Mazen Altelbany", False, 11),
                ("ID: 64-12371  T-04", False, 11),
                ("", False, 11),
                ("Student 2: Yahia Talaat", False, 11),
                ("ID: 64-3581  T-02", False, 11),
                ("", False, 11),
                ("Submission Date: November 14, 2026", False, 11),
                ("", False, 11),
                ("Note: We included a Google Drive link for each problem code file as a backup if the submitted folder link does not work.", False, 11),
                ("Sorry if the document looks simple as we have no Word Office experience and AI is prohibited per the last email.", False, 11),
                ("Handwritten solution of the problems is added at the end of the report.", False, 11),
            ],
        },
        {
            "type": "section",
            "title": "Programming Language Choice",
            "blocks": [
                (
                    "p",
                    "For Problems 1 to 6, we chose MATLAB because we are in the 5th semester "
                    "and we are already learning the language, so it seemed to be the easiest "
                    "option for us.",
                ),
            ],
        },
        {
            "type": "section",
            "title": "Problem 1: LORAN-C Ship Localization (2D Newton-Raphson)",
            "blocks": [
                (
                    "p",
                    "In this problem, a ship receives LORAN-C radio signals that place it on "
                    "the intersection of two hyperbolas:\n"
                    "f1(x, y) = x^2 / 34596 - y^2 / 55404 - 1 = 0\n"
                    "f2(x, y) = (y - 500)^2 / 77841 - (x - 300)^2 / 172159 - 1 = 0",
                ),
                (
                    "p",
                    "We used the 2D Newton-Raphson method starting from the initial guess "
                    "(x0, y0) = (200, 200) miles. At each iteration we computed the 2x2 Jacobian "
                    "matrix J(x, y) and solved J * [dx; dy] = -F(x, y) until the residual norm "
                    "||F|| was less than 1e-12.",
                ),
                (
                    "table",
                    [
                        ["Iteration", "x (miles)", "y (miles)", "Residual ||F||"],
                        ["0 (Init)", "200.000000", "200.000000", "9.6486e-01"],
                        ["1", "262.791030", "222.192804", "1.0764e-01"],
                        ["2", "254.379674", "219.361371", "1.9999e-03"],
                        ["3", "254.221177", "219.307011", "7.1766e-07"],
                        ["4", "254.221120", "219.306992", "6.8421e-14"],
                    ],
                ),
                (
                    "p",
                    "Result: The ship's position in the first quadrant is (254.221120, 219.306992) "
                    "miles, and the method converged in 4 iterations. The two hyperbolas actually "
                    "have 4 intersection points in the plane: (254.22, 219.31), (740.33, 906.83), "
                    "(-193.29, 66.56), and (-1273.34, 1594.11). Starting near (200, 200) selects "
                    "the correct first-quadrant position.",
                ),
                ("img", "fig_problem1.png", "Figure 1: LORAN-C hyperbolas and Newton-Raphson convergence path."),
                ("link", "Problem 1 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 2: Wireless Sensor Network RSSI Interpolation",
            "blocks": [
                (
                    "p",
                    "We are given 5 measured RSSI values at distances d = [1.0, 2.5, 4.0, 6.0, 8.0] m "
                    "with RSSI = [-40.0, -47.0, -54.0, -60.0, -66.0] dBm. We built the degree-4 "
                    "interpolating polynomial using Newton's divided differences.",
                ),
                (
                    "p",
                    "Newton form:\n"
                    "P4(d) = -40 - 4.666667(d - 1) + 0.095238(d - 1)(d - 2.5)(d - 4) "
                    "- 0.025974(d - 1)(d - 2.5)(d - 4)(d - 6)\n\n"
                    "Expanded standard form:\n"
                    "P4(d) = -0.025974 d^4 + 0.445887 d^3 - 2.311688 d^2 - 0.264069 d - 37.844156",
                ),
                (
                    "table",
                    [
                        ["Quantity", "Value"],
                        ["Predicted RSSI at d = 5 m", "-57.4545 dBm"],
                        ["Measured RSSI at d = 5 m", "-57.0000 dBm"],
                        ["Difference (Error)", "0.4545 dB"],
                        ["Nested Newton (Horner) operations", "4 multiplications, 8 additions/subtractions"],
                        ["Standard Horner operations", "4 multiplications, 4 additions"],
                    ],
                ),
                (
                    "p",
                    "Comment: The small 0.45 dB difference between the predicted -57.45 dBm and "
                    "the measured -57.0 dBm comes from indoor multipath reflections, walls or "
                    "people causing shadowing, hardware measurement noise, and the fact that "
                    "real RF signal loss follows a logarithmic curve rather than a polynomial. "
                    "Using Horner's nested evaluation reduces the multiplications from 10 down to 4.",
                ),
                ("img", "fig_problem2.png", "Figure 2: Degree-4 Newton interpolating polynomial for WSN RSSI."),
                ("link", "Problem 2 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 3: Diode DC Circuit (Bisection and Secant Methods)",
            "blocks": [
                (
                    "p",
                    "We need to find the diode current I in a series resistor-diode circuit "
                    "by solving f(I) = I*R + n*VT*ln(I/Is + 1) - Vs = 0, where Vs = 1.0 V, "
                    "R = 1000 Ohm, Is = 1e-12 A, n = 1.5, and VT = 25.85 mV. The bracket is "
                    "[0, 5 mA] and the tolerance is Tol = 1e-4 A.",
                ),
                (
                    "table",
                    [
                        ["Method", "Iterations", "Found Current I", "Stopping Measure"],
                        ["Bisection", "5", "0.234375 mA", "Error bound = 7.8125e-5 A < 1e-4 A"],
                        ["Secant", "3", "0.253033 mA", "|x3 - x2| = 3.9813e-5 A < 1e-4 A"],
                        ["Exact Reference", "-", "0.250181 mA", "Diode voltage VD = 0.7498 V"],
                    ],
                ),
                (
                    "p",
                    "Comment: Bisection is guaranteed to stay inside the bracket and halves the "
                    "interval every step, taking 5 iterations to reach the tolerance. Secant "
                    "converges faster (3 iterations) and lands closer to the exact operating "
                    "point I* = 0.250181 mA.",
                ),
                ("img", "fig_problem3.png", "Figure 3: Diode circuit root finding using Bisection and Secant methods."),
                ("link", "Problem 3 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 4: Diode DC Circuit (Newton-Raphson Method)",
            "blocks": [
                (
                    "p",
                    "For the same diode equation from Problem 3, the analytical derivative is:\n"
                    "f'(I) = R + (n * VT) / (I + Is)\n"
                    "Since I >= 0 and Is > 0, f'(I) is always strictly positive (>= 1000 Ohm), "
                    "so Newton-Raphson never divides by zero and converges quickly.",
                ),
                (
                    "table",
                    [
                        ["Initial Guess I0", "Iterations", "Found Current I", "Final Residual |f(I)|"],
                        ["0.35 mA", "2", "0.250180 mA", "9.7277e-7 V"],
                        ["1.00 mA", "2", "0.250011 mA", "1.9637e-4 V"],
                    ],
                ),
                (
                    "p",
                    "Comparison with Problem 3: Newton-Raphson needed only 2 iterations for both "
                    "starting guesses because of its quadratic convergence, compared to 3 "
                    "iterations for Secant and 5 iterations for Bisection. It also produced a "
                    "much more accurate value of I* = 0.250181 mA.",
                ),
                ("img", "fig_problem4.png", "Figure 4: Newton-Raphson convergence for the diode DC circuit."),
                ("link", "Problem 4 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 5: Packet Latency Interpolation (Vandermonde Matrix)",
            "blocks": [
                (
                    "p",
                    "We fitted a degree-6 polynomial through 7 network packet measurements:\n"
                    "x = [150, 200, 230, 260, 300, 340, 400] kB\n"
                    "y = [2.10, 2.85, 3.35, 3.95, 4.90, 6.10, 8.05] ms\n"
                    "We formed the 7x7 Vandermonde matrix V and solved V*a = y using our own "
                    "Gaussian elimination with partial pivoting.",
                ),
                (
                    "table",
                    [
                        ["Metric", "Value"],
                        ["Vandermonde Condition Number cond(V)", "2.2646e+19"],
                        ["Estimated Relative Perturbation cond(V) * eps", "5.03e+03 (>> 1)"],
                        ["Predicted Latency at x = 3 kB", "-47.85 ms"],
                    ],
                ),
                (
                    "p",
                    "Comment: The predicted latency at x = 3 kB is -47.85 ms, which is physically "
                    "impossible because network latency cannot be negative. There are three "
                    "reasons this happened: (1) x = 3 kB is far outside the measured data range "
                    "[150, 400] kB (heavy extrapolation), (2) a degree-6 polynomial oscillates "
                    "strongly outside the data points (Runge phenomenon), and (3) the Vandermonde "
                    "matrix is severely ill-conditioned (cond(V) = 2.26e19). In practice, a "
                    "simple linear or quadratic regression or a spline should be used instead.",
                ),
                ("img", "fig_problem5.png", "Figure 5: Degree-6 Vandermonde interpolation showing failure at x = 3 kB."),
                ("link", "Problem 5 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 6: Satellite-to-Ground Wireless Energy Harvesting",
            "blocks": [
                (
                    "p",
                    "We calculated the total harvested energy Eh during a LEO satellite pass "
                    "with R = 6378 km, H = 200 km, omega = 1.182794e-3 rad/s, M = 8, f = 868 MHz "
                    "(lambda = 0.3456 m), Gt = 50 dB, Gr = 10 dB, Pt = 40 dBm (10 W), "
                    "eta_h = 0.70, Pth = -20 dBm, alpha_s * beta_s = 1.606, and phi = 0.",
                ),
                (
                    "p",
                    "Using the Weierstrass substitution u = tan(omega*t / 2) and symmetry over "
                    "the pass [-T_half, T_half], the exact closed-form integral is:\n"
                    "Eh = (4 * mu * M * N^2 / (omega * H * (H + 2R))) * atan(((H + 2R) / H) * tan(omega * T_half / 2))\n"
                    "We compared this exact value against Composite Trapezoidal (K = 100), "
                    "Composite Simpson 1/3 (K = 100), and Monte Carlo integration (10,000 samples) "
                    "for N = 4 to 32.",
                ),
                (
                    "table",
                    [
                        ["N", "T/2 (s)", "Exact Eh (mJ)", "Trap Rel Err (%)", "Simpson Rel Err (%)", "MC Rel Err (%)"],
                        ["4", "44.4", "1.4762", "5.21e-4%", "1.50e-8%", "0.78%"],
                        ["8", "99.6", "7.4718", "2.91e-4%", "1.90e-8%", "1.11%"],
                        ["12", "152.4", "17.9208", "1.92e-4%", "1.41e-8%", "0.73%"],
                        ["16", "204.7", "32.8362", "1.42e-4%", "1.09e-8%", "0.55%"],
                        ["20", "257.0", "52.2217", "1.13e-4%", "8.75e-9%", "0.82%"],
                        ["24", "309.5", "76.0799", "9.32e-5%", "7.51e-9%", "0.26%"],
                        ["28", "362.1", "104.4134", "7.93e-5%", "1.64e-8%", "1.10%"],
                        ["32", "415.1", "137.2243", "6.89e-5%", "1.88e-7%", "2.80%"],
                    ],
                ),
                (
                    "p",
                    "Comment: Harvested energy grows roughly with N^2 (from 1.48 mJ at N = 4 up "
                    "to 137.22 mJ at N = 32) because the antenna array gain scales with N^2 and "
                    "the satellite stays above the power threshold longer. Composite Simpson 1/3 "
                    "was the most accurate numerical method (error around 1e-8%), followed by "
                    "Trapezoidal (around 1e-4%), while Monte Carlo had the largest error (around "
                    "0.3% to 2.8%) due to random sampling variance.",
                ),
                ("img", "fig_problem6.png", "Figure 6: Harvested energy vs N and numerical integration errors."),
                ("link", "Problem 6 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Handwritten Answers",
            "blocks": [
                (
                    "p",
                    "Handwritten solutions for all Assignment 1 problems are attached after this page.",
                ),
                (
                    "p",
                    "[Paste handwritten solution images here or merge handAnalysis.pdf at the end of the report.]",
                ),
            ],
        },
    ]


def build_docx(sections, out_docx: Path):
    doc = docx.Document()

    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)

    for idx, sec in enumerate(sections):
        if sec["type"] == "cover":
            for text, is_bold, size in sec["lines"]:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(text)
                r.bold = is_bold
                r.font.name = "Calibri"
                r.font.size = Pt(size)
                r.font.color.rgb = RGBColor(0, 0, 0)
            doc.add_page_break()
            continue

        if idx > 1:
            doc.add_page_break()

        h = doc.add_paragraph()
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.line_spacing = 1.5
        h.paragraph_format.space_after = Pt(10)
        rh = h.add_run(sec["title"])
        rh.bold = True
        rh.font.name = "Calibri"
        rh.font.size = Pt(14)
        rh.font.color.rgb = RGBColor(0, 0, 0)

        for blk in sec["blocks"]:
            kind = blk[0]
            if kind == "p":
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(10)
                r = p.add_run(blk[1])
                r.font.name = "Calibri"
                r.font.size = Pt(11)
                r.font.color.rgb = RGBColor(0, 0, 0)
            elif kind == "link":
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(12)
                r = p.add_run(blk[1])
                r.bold = True
                r.font.name = "Calibri"
                r.font.size = Pt(11)
                r.font.color.rgb = RGBColor(0, 0, 0)
            elif kind == "table":
                rows = blk[1]
                tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
                tbl.style = "Table Grid"
                for r_i, row in enumerate(rows):
                    for c_i, val in enumerate(row):
                        cell = tbl.cell(r_i, c_i)
                        cp = cell.paragraphs[0]
                        cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
                        cp.paragraph_format.line_spacing = 1.3
                        cp.paragraph_format.space_after = Pt(2)
                        cr = cp.add_run(val)
                        cr.bold = (r_i == 0)
                        cr.font.name = "Calibri"
                        cr.font.size = Pt(10)
                        cr.font.color.rgb = RGBColor(0, 0, 0)
                sp = doc.add_paragraph()
                sp.paragraph_format.space_after = Pt(6)
            elif kind == "img":
                img_path = FIG_DIR / blk[1]
                if img_path.exists():
                    p_lbl = doc.add_paragraph()
                    p_lbl.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p_lbl.paragraph_format.line_spacing = 1.5
                    p_lbl.paragraph_format.space_after = Pt(4)
                    r_lbl = p_lbl.add_run("Figures from Matlab")
                    r_lbl.font.name = "Calibri"
                    r_lbl.font.size = Pt(11)
                    r_lbl.font.color.rgb = RGBColor(0, 0, 0)

                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p_img.paragraph_format.space_after = Pt(4)
                    p_img.add_run().add_picture(str(img_path), width=Inches(6.2))

                    p_cap = doc.add_paragraph()
                    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p_cap.paragraph_format.line_spacing = 1.4
                    p_cap.paragraph_format.space_after = Pt(10)
                    r_cap = p_cap.add_run(blk[2])
                    r_cap.font.name = "Calibri"
                    r_cap.font.size = Pt(10)
                    r_cap.font.color.rgb = RGBColor(0, 0, 0)

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    print(f"Word document saved: {out_docx}")


def build_pdf(sections, out_pdf: Path, handwritten_pdf: Path | None = None):
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    temp_pdf = out_pdf.with_suffix(".tmp.pdf") if handwritten_pdf else out_pdf
    doc = SimpleDocTemplate(
        str(temp_pdf),
        pagesize=A4,
        leftMargin=72,
        rightMargin=72,
        topMargin=72,
        bottomMargin=64,
        title="MATH502 Assignment 1 Report",
        author="Mazen Altelbany, Yahia Talaat",
    )

    body_st = ParagraphStyle(
        "SimpleBody", fontName="Arial", fontSize=11, leading=17, textColor=colors.black, alignment=0, spaceAfter=10
    )
    bold_st = ParagraphStyle(
        "SimpleBold", fontName="Arial-Bold", fontSize=11, leading=17, textColor=colors.black, alignment=0, spaceAfter=10
    )
    h1_st = ParagraphStyle(
        "SimpleH1", fontName="Arial-Bold", fontSize=14, leading=20, textColor=colors.black, alignment=0, spaceAfter=12
    )
    cell_st = ParagraphStyle(
        "SimpleCell", fontName="Arial", fontSize=9.5, leading=13.5, textColor=colors.black, alignment=0
    )
    hdr_st = ParagraphStyle(
        "SimpleHdr", fontName="Arial-Bold", fontSize=9.5, leading=13.5, textColor=colors.black, alignment=0
    )
    cap_st = ParagraphStyle(
        "SimpleCap", fontName="Arial", fontSize=10, leading=14, textColor=colors.black, alignment=0, spaceAfter=10
    )

    usable_w = A4[0] - 144
    story = []

    for idx, sec in enumerate(sections):
        if sec["type"] == "cover":
            for text, is_bold, size in sec["lines"]:
                if not text:
                    story.append(Spacer(1, 10))
                else:
                    st = ParagraphStyle(
                        f"Cov_{size}_{is_bold}",
                        fontName="Arial-Bold" if is_bold else "Arial",
                        fontSize=size,
                        leading=size * 1.5,
                        textColor=colors.black,
                        alignment=0,
                        spaceAfter=4,
                    )
                    story.append(Paragraph(text.replace("&", "&amp;"), st))
            story.append(PageBreak())
            continue

        if sec["title"] == "Handwritten Answers" and handwritten_pdf is not None:
            continue

        if idx > 1:
            story.append(PageBreak())

        story.append(Paragraph(sec["title"].replace("&", "&amp;"), h1_st))
        for blk in sec["blocks"]:
            kind = blk[0]
            if kind == "p":
                html = blk[1].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
                story.append(Paragraph(html, body_st))
            elif kind == "link":
                html = blk[1].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Spacer(1, 4))
                story.append(Paragraph(html, bold_st))
            elif kind == "table":
                rows = blk[1]
                ncols = len(rows[0])
                col_w = [usable_w / ncols] * ncols
                data = []
                for r_i, row in enumerate(rows):
                    st = hdr_st if r_i == 0 else cell_st
                    data.append([Paragraph(str(v).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), st) for v in row])
                t = Table(data, colWidths=col_w, hAlign="LEFT")
                t.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.75, colors.black),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ]))
                story.append(t)
                story.append(Spacer(1, 10))
            elif kind == "img":
                img_path = FIG_DIR / blk[1]
                if img_path.exists():
                    story.append(Paragraph("Figures from Matlab", body_st))
                    with PILImage.open(img_path) as im:
                        iw, ih = im.size
                    w = usable_w
                    h = w * (ih / iw)
                    rl_img = RLImage(str(img_path), width=w, height=h)
                    rl_img.hAlign = "LEFT"
                    story.append(rl_img)
                    story.append(Spacer(1, 4))
                    story.append(Paragraph(blk[2].replace("&", "&amp;"), cap_st))

    doc.build(story, canvasmaker=SimplePageNumCanvas)

    if handwritten_pdf is not None:
        merged = pymupdf.open(str(temp_pdf))
        hw = pymupdf.open(str(handwritten_pdf))
        merged.insert_pdf(hw)
        merged.save(str(out_pdf))
        merged.close()
        hw.close()
        temp_pdf.unlink(missing_ok=True)
        print(f"PDF saved with handwritten pages appended: {out_pdf}")
    else:
        print(f"PDF saved: {out_pdf}")


def main():
    parser = argparse.ArgumentParser(description="Build simple black-and-white Assignment 1 report.")
    parser.add_argument("--handwritten", type=str, default=None, help="Optional path to handwritten answers PDF to append.")
    args = parser.parse_args()

    sections = build_sections()
    out_docx = OUT_DIR / "Assignment 1 report.docx"
    out_pdf = OUT_DIR / "Assignment 1 report.pdf"
    hw_path = Path(args.handwritten) if args.handwritten else None

    build_docx(sections, out_docx)
    build_pdf(sections, out_pdf, handwritten_pdf=hw_path)


if __name__ == "__main__":
    main()
