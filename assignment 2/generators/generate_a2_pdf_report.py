"""
MATH502 Assignment 2 Formal Report PDF Generator
German University in Cairo (GUC) - Faculty of IET
Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
Instructor: Dr. Mohammad Shehab | TA: Eng. Bahaaeldin Ibrahim
"""

import json
import os
import shutil
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
FIG_DIR  = BASE_DIR / "figures"

pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Italic', 'C:/Windows/Fonts/ariali.ttf'))
pdfmetrics.registerFont(TTFont('Arial-BoldItalic', 'C:/Windows/Fonts/arialbi.ttf'))
registerFontFamily('Arial', normal='Arial', bold='Arial-Bold', italic='Arial-Italic', boldItalic='Arial-BoldItalic')


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and draw running headers and footers with 'Page X of Y'."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        if self._pageNumber > 1:
            self.saveState()
            self.setFont('Arial-Bold', 8)
            self.setFillColor(colors.HexColor('#1e3a8a'))
            self.drawString(54, 752, 'GERMAN UNIVERSITY IN CAIRO')
            self.setFont('Arial', 8)
            self.setFillColor(colors.HexColor('#64748b'))
            self.drawString(195, 752, '|   MATH502: Numerical Methods   |   Assignment 2 Report')

            self.setStrokeColor(colors.HexColor('#cbd5e1'))
            self.setLineWidth(0.75)
            self.line(54, 744, 558, 744)

            self.line(54, 44, 558, 44)
            self.setFont('Arial', 8)
            self.setFillColor(colors.HexColor('#64748b'))
            self.drawString(54, 32, 'Faculty of Information Engineering and Technology (IET) -- Dr. Mohammad Shehab')
            self.drawRightString(558, 32, f'Page {self._pageNumber} of {page_count}')
            self.restoreState()


def build_pdf():
    out_dir = ROOT_DIR / "MATH502_Assignment2_Submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_filename = str(out_dir / "MATH502_Assignment2_Report.pdf")

    with open(BASE_DIR / "problem6_results.json", "r", encoding="utf-8") as fh:
        p6 = json.load(fh)

    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=48,
        bottomMargin=48,
        title="MATH502 Assignment 2 Report",
        author="Mazen Altelbany & Yahia Talaat",
        subject="MATH502 Numerical Methods - Assignment 2",
        creator="MATLAB R2026a / ReportLab"
    )

    styles = getSampleStyleSheet()
    c_primary   = colors.HexColor('#1e3a8a')
    c_secondary = colors.HexColor('#0d9488')
    c_dark      = colors.HexColor('#0f172a')
    c_slate     = colors.HexColor('#475569')
    c_bg_light  = colors.HexColor('#f8fafc')
    c_border    = colors.HexColor('#cbd5e1')

    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'], fontName='Arial', fontSize=8.4, leading=11.4, textColor=c_dark)
    cover_title_style = ParagraphStyle('CoverTitle', parent=body_style, fontName='Arial-Bold', fontSize=21, leading=25, textColor=c_primary, alignment=1)
    cover_subtitle_style = ParagraphStyle('CoverSubtitle', parent=body_style, fontName='Arial', fontSize=10.5, leading=14.5, textColor=c_slate, alignment=1)
    h1_style = ParagraphStyle('H1_Custom', parent=body_style, fontName='Arial-Bold', fontSize=11.8, leading=14.5, textColor=c_primary, spaceBefore=5, spaceAfter=2, keepWithNext=True)
    h2_style = ParagraphStyle('H2_Custom', parent=body_style, fontName='Arial-Bold', fontSize=9.6, leading=12.5, textColor=c_secondary, spaceBefore=4, spaceAfter=2, keepWithNext=True)
    h3_style = ParagraphStyle('H3_Custom', parent=body_style, fontName='Arial-Bold', fontSize=9, leading=12, textColor=c_slate, spaceBefore=4, spaceAfter=2, keepWithNext=True)
    callout_style = ParagraphStyle('CalloutText', parent=body_style, fontSize=8.1, leading=11.0, textColor=c_dark)
    table_cell_style = ParagraphStyle('TableCell', parent=body_style, fontSize=7.5, leading=9.8, textColor=c_dark, alignment=1)
    table_cell_left = ParagraphStyle('TableCellLeft', parent=body_style, fontSize=7.5, leading=9.8, textColor=c_dark)
    table_hdr_style = ParagraphStyle('TableHdr', parent=body_style, fontName='Arial-Bold', fontSize=7.5, leading=9.8, textColor=colors.white, alignment=1)
    caption_style = ParagraphStyle('Caption', parent=body_style, fontName='Arial-Italic', fontSize=7.5, leading=9.8, textColor=c_slate, alignment=1)

    def make_box(html_text, bg='#f8fafc', border=c_border):
        t = Table([[Paragraph(html_text, callout_style)]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(bg) if isinstance(bg, str) else bg),
            ('BOX', (0, 0), (-1, -1), 0.9, border),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        return t

    def make_figure(img_path, width, height, cap_html):
        return KeepTogether([
            Image(img_path, width=width, height=height),
            Spacer(1, 2),
            Paragraph(cap_html, caption_style)
        ])

    story = []

    # =========================================================================
    # PAGE 1: COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 28))
    story.append(Paragraph("GERMAN UNIVERSITY IN CAIRO (GUC)", ParagraphStyle('GUC_Hdr', parent=cover_title_style, fontSize=13, leading=16, textColor=c_slate)))
    story.append(Paragraph("Faculty of Information Engineering and Technology (IET)", ParagraphStyle('GUC_Sub', parent=cover_subtitle_style, fontSize=10, leading=13, textColor=c_slate)))
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=2, color=c_primary, spaceBefore=4, spaceAfter=16))

    story.append(Paragraph("MATH502: NUMERICAL METHODS", ParagraphStyle('CourseCode', parent=cover_subtitle_style, fontName='Arial-Bold', fontSize=11.5, leading=14.5, textColor=c_secondary)))
    story.append(Spacer(1, 8))
    story.append(Paragraph("ASSIGNMENT 2 REPORT", cover_title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Numerical Differentiation, Linear System Factorizations &amp; Iterative Solvers,<br/>"
        "Runge-Kutta Initial Value Problems, Network Optimization, and Multi-Layer MNIST Regression",
        cover_subtitle_style
    ))
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1, color=c_border, spaceBefore=2, spaceAfter=16))

    info_data = [
        [Paragraph("<b>Course Instructor:</b>", body_style), Paragraph("Dr. Mohammad Shehab", body_style)],
        [Paragraph("<b>Teaching Assistant:</b>", body_style), Paragraph("Eng. Bahaaeldin Ibrahim (bahaaeldin.ibrahim@guc.edu.eg)", body_style)],
        [Paragraph("<b>Programming Languages:</b>", body_style), Paragraph("MATLAB R2026a (Problems 1--5) &amp; Python 3.11 / NumPy / PyTorch (Problem 6)", body_style)],
        [Paragraph("<b>Submission Deadline:</b>", body_style), Paragraph("December 15, 2026", body_style)],
        [Paragraph("<b>Student 1 Name &amp; ID:</b>", body_style), Paragraph("Mazen Altelbany &nbsp;&nbsp;|&nbsp;&nbsp; <b>ID:</b> 64-12371 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Tutorial:</b> T-04", body_style)],
        [Paragraph("<b>Student 2 Name &amp; ID:</b>", body_style), Paragraph("Yahia Talaat &nbsp;&nbsp;|&nbsp;&nbsp; <b>ID:</b> 64-3581 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Tutorial:</b> T-02", body_style)],
    ]
    info_table = Table(info_data, colWidths=[142, 362])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_bg_light),
        ('BOX', (0, 0), (-1, -1), 1, c_primary),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("<b>Report Outline &amp; Table of Contents:</b>", h3_style))
    story.append(Spacer(1, 4))
    toc_data = [
        [Paragraph("<b>Section</b>", table_hdr_style), Paragraph("<b>Topic &amp; Numerical Methods Implemented</b>", table_hdr_style), Paragraph("<b>Page</b>", table_hdr_style)],
        [Paragraph("Section 1", table_cell_style), Paragraph("Programming Language Selection &amp; First-Principles Policy (MATLAB &amp; Python)", table_cell_left), Paragraph("2", table_cell_style)],
        [Paragraph("Section 2", table_cell_style), Paragraph("Problem 1: Smoothly Windowed Spectrum Envelope -- Analytical Derivatives &amp; O(h<super>2</super>) Stencils", table_cell_left), Paragraph("2", table_cell_style)],
        [Paragraph("Section 3", table_cell_style), Paragraph("Problem 2: Photometric Stereo Surface Shape LSE -- Gauss, Cholesky, LU, Jacobi, Gauss-Seidel", table_cell_left), Paragraph("4", table_cell_style)],
        [Paragraph("Section 4", table_cell_style), Paragraph("Problem 3: Rectifier Power Supply 150 &mu;F Capacitor ODE -- Euler, Heun, Midpoint &amp; Ralston RK2", table_cell_left), Paragraph("5", table_cell_style)],
        [Paragraph("Section 5", table_cell_style), Paragraph("Problem 4: Classical 4th-Order Runge-Kutta (RK4) on Singular IVP (h = 2<super>-7</super>)", table_cell_left), Paragraph("6", table_cell_style)],
        [Paragraph("Section 6", table_cell_style), Paragraph("Problem 5: Two-Path M/M/1 Network Delay -- Symbolic Hessian, Convexity &amp; Newton Optimization", table_cell_left), Paragraph("7", table_cell_style)],
        [Paragraph("Section 7", table_cell_style), Paragraph("Problem 6 (Bonus): Multi-Layer Regression &amp; Gradient Optimization on MNIST (mnist_784)", table_cell_left), Paragraph("8", table_cell_style)],
    ]
    toc_table = Table(toc_data, colWidths=[66, 388, 50])
    toc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(toc_table)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: SECTION 1 & PROBLEM 1 (DERIVATION & RESULTS TABLE)
    # =========================================================================
    story.append(Paragraph("1. Programming Language Selection &amp; Justification", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
    story.append(Paragraph(
        "<b>MATLAB (MathWorks R2026a)</b> was selected for Problems 1--5, and <b>Python 3.11 (Classical NumPy + PyTorch verification)</b> was selected for Problem 6 per the problem specification:<br/>"
        "1. <b>Strict First-Principles Algorithmic Transparency:</b> Every numerical method across Problems 1--5 is implemented explicitly from scratch in MATLAB using "
        "fundamental loops (<code>for</code>, <code>while</code>) and conditional branches (<code>if</code>/<code>else</code>). For Problem 6, the full MLP forward pass, MSE backpropagation, L2 regularization, "
        "mini-batch SGD, and momentum updates are coded from scratch in classical NumPy, then cross-verified against PyTorch autograd and closed-form Ridge normal equations.<br/>"
        "2. <b>IEEE 754 Floating-Point Precision:</b> High-precision arithmetic enables exact quantification of O(h<super>2</super>) truncation errors, iterative divergence rates, ODE step-size stiffness, quadratic Newton convergence, and deep MLP gradient parity.<br/>"
        "3. <b>Unified Engineering Prototyping:</b> Clean vector/matrix workflows suited to spectral processing (Problem 1), photometric vision (Problem 2), power electronics (Problem 3), singular IVPs (Problem 4), M/M/1 networks (Problem 5), and MNIST regression (Problem 6).",
        body_style
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("2. Problem 1: Smoothly Windowed Spectrum Envelope Derivatives", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
    story.append(make_box(
        "<b>Problem Statement:</b> Given the analytic prototype spectrum envelope <i>f</i>(<i>x</i>) = ln(<i>g</i>(<i>x</i>)) on 0 &le; <i>x</i> &le; 1, where "
        "<i>g</i>(<i>x</i>) = 50<i>x</i><super>2</super> + 3 sin <i>x</i> &minus; <i>e</i><super>cos <i>x</i></super> + &pi;<super>2<i>x</i></super>:<br/>"
        "(a) Find analytically <i>f'</i>(<i>x</i>), <i>f''</i>(<i>x</i>), <i>f'</i>(0.5), and <i>f''</i>(0.5). &nbsp;&nbsp; "
        "(b) Compute <i>f'</i>(<i>x</i>) and <i>f'</i>(0.5) via O(<i>h</i><super>2</super>) forward difference (<i>h</i> = 0.05).<br/>"
        "(c) Compute <i>f'</i>(<i>x</i>) and <i>f'</i>(0.5) via O(<i>h</i><super>2</super>) centered difference (<i>h</i> = 0.05). &nbsp;&nbsp; "
        "(d) Compute absolute errors at <i>x</i> = 0.5."
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>Part (a): Analytical First and Second Derivatives</b>", h2_style))
    story.append(Paragraph(
        "Let <i>g</i>(<i>x</i>) = 50<i>x</i><super>2</super> + 3 sin <i>x</i> &minus; <i>e</i><super>cos <i>x</i></super> + &pi;<super>2<i>x</i></super>. "
        "Note that <i>g</i>(0) = 1 &minus; <i>e</i> = &minus;1.71828 &lt; 0 and <i>g</i>(<i>x</i>) &gt; 0 for all <i>x</i> &gt; 0.135824, so <i>f</i>(<i>x</i>) = ln(<i>g</i>(<i>x</i>)) "
        "is smooth and real-valued throughout [0.20, 1.00] containing <i>x</i> = 0.5. Using d(&pi;<super>2<i>x</i></super>)/d<i>x</i> = 2 ln(&pi;) &pi;<super>2<i>x</i></super> and "
        "d(<i>e</i><super>cos <i>x</i></super>)/d<i>x</i> = &minus;sin(<i>x</i>)<i>e</i><super>cos <i>x</i></super>:",
        body_style
    ))
    story.append(Spacer(1, 2))
    story.append(make_box(
        "<i>g'</i>(<i>x</i>) = 100<i>x</i> + 3 cos <i>x</i> + sin(<i>x</i>)<i>e</i><super>cos <i>x</i></super> + 2 ln(&pi;) &pi;<super>2<i>x</i></super><br/>"
        "<i>g''</i>(<i>x</i>) = 100 &minus; 3 sin <i>x</i> + (cos <i>x</i> &minus; sin<super>2</super><i>x</i>)<i>e</i><super>cos <i>x</i></super> + 4(ln &pi;)<super>2</super> &pi;<super>2<i>x</i></super><br/>"
        "<b><i>f'</i>(<i>x</i>) = <i>g'</i>(<i>x</i>) / <i>g</i>(<i>x</i>)</b>, &nbsp;&nbsp;&nbsp;&nbsp; "
        "<b><i>f''</i>(<i>x</i>) = [ <i>g''</i>(<i>x</i>)<i>g</i>(<i>x</i>) &minus; (<i>g'</i>(<i>x</i>))<super>2</super> ] / [ <i>g</i>(<i>x</i>) ]<super>2</super></b>"
    ))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "Evaluating at <i>x</i> = 0.5 rad: <i>g</i>(0.5) = 14.6747907248, <i>g'</i>(0.5) = 60.9783537617, and <i>g''</i>(0.5) = 116.5866277240. Substituting gives "
        "<b><i>f'</i>(0.5) = 4.1553133469</b> and <b><i>f''</i>(0.5) = &minus;9.3219414231</b> (concave-downward envelope curvature).",
        body_style
    ))

    story.append(Paragraph("<b>Parts (b), (c) &amp; (d): O(h<super>2</super>) Finite-Difference Stencils (h = 0.05) &amp; Error Analysis</b>", h2_style))
    story.append(Paragraph(
        "Combining Taylor expansions at <i>x</i>+<i>h</i> and <i>x</i>+2<i>h</i> cancels the O(<i>h</i>) term to give the 3-point O(<i>h</i><super>2</super>) forward stencil, "
        "while subtracting <i>f</i>(<i>x</i>&minus;<i>h</i>) from <i>f</i>(<i>x</i>+<i>h</i>) yields the symmetric 2-point O(<i>h</i><super>2</super>) centered stencil:<br/>"
        "&bull; <b>Part (b) Forward O(<i>h</i><super>2</super>):</b> &nbsp; <i>f'</i><sub>fwd</sub>(<i>x</i>) = [&minus;<i>f</i>(<i>x</i>+2<i>h</i>) + 4<i>f</i>(<i>x</i>+<i>h</i>) &minus; 3<i>f</i>(<i>x</i>)] / (2<i>h</i>) "
        "= &minus;10<i>f</i>(<i>x</i>+0.10) + 40<i>f</i>(<i>x</i>+0.05) &minus; 30<i>f</i>(<i>x</i>), truncation error +(<i>h</i><super>2</super>/3)<i>f'''</i>(&xi;).<br/>"
        "&bull; <b>Part (c) Centered O(<i>h</i><super>2</super>):</b> &nbsp; <i>f'</i><sub>cen</sub>(<i>x</i>) = [<i>f</i>(<i>x</i>+<i>h</i>) &minus; <i>f</i>(<i>x</i>&minus;<i>h</i>)] / (2<i>h</i>) "
        "= 10<i>f</i>(<i>x</i>+0.05) &minus; 10<i>f</i>(<i>x</i>&minus;0.05), truncation error &minus;(<i>h</i><super>2</super>/6)<i>f'''</i>(&eta;).<br/>"
        "Using <i>f</i>(0.45) = 2.4656371008, <i>f</i>(0.50) = 2.6861311050, <i>f</i>(0.55) = 2.8831296686, and <i>f</i>(0.60) = 3.0615726259:",
        body_style
    ))
    story.append(Spacer(1, 3))

    p1_table = Table([
        [Paragraph("<b>Derivative Method</b>", table_hdr_style), Paragraph("<b>Stencil Formula (h = 0.05)</b>", table_hdr_style), Paragraph("<b>Computed Value at x = 0.5</b>", table_hdr_style), Paragraph("<b>Absolute Error |e|</b>", table_hdr_style), Paragraph("<b>Rel. Error (%)</b>", table_hdr_style)],
        [Paragraph("Analytical <i>f'</i>(0.5) [Part a]", table_cell_left), Paragraph("<i>g'</i>(0.5) / <i>g</i>(0.5)", table_cell_style), Paragraph("<b>4.1553133469</b>", table_cell_style), Paragraph("0 (Exact Ref)", table_cell_style), Paragraph("0.0000 %", table_cell_style)],
        [Paragraph("Analytical <i>f''</i>(0.5) [Part a]", table_cell_left), Paragraph("(<i>g''g</i> &minus; <i>g'</i><super>2</super>) / <i>g</i><super>2</super>", table_cell_style), Paragraph("<b>&minus;9.3219414231</b>", table_cell_style), Paragraph("0 (Exact Ref)", table_cell_style), Paragraph("0.0000 %", table_cell_style)],
        [Paragraph("Forward O(<i>h</i><super>2</super>) [Part b]", table_cell_left), Paragraph("[&minus;<i>f</i>(0.60)+4<i>f</i>(0.55)&minus;3<i>f</i>(0.50)]/0.10", table_cell_style), Paragraph("<b>4.1255273373</b>", table_cell_style), Paragraph("<b>2.978601 &times; 10<super>-2</super></b>", table_cell_style), Paragraph("0.7168 %", table_cell_style)],
        [Paragraph("Centered O(<i>h</i><super>2</super>) [Part c]", table_cell_left), Paragraph("[<i>f</i>(0.55) &minus; <i>f</i>(0.45)] / 0.10", table_cell_style), Paragraph("<b>4.1749256779</b>", table_cell_style), Paragraph("<b>1.961233 &times; 10<super>-2</super></b>", table_cell_style), Paragraph("0.4720 %", table_cell_style)],
    ], colWidths=[112, 146, 98, 86, 62])
    p1_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))
    story.append(p1_table)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: PROBLEM 1 GRID PROFILE & FIGURE 1
    # =========================================================================
    story.append(Paragraph("Problem 1 (Continued): Discrete Frequency Grid Profile &amp; Truncation Error Behavior", h2_style))
    story.append(Paragraph(
        "Evaluating the numerical derivative expressions <i>f'</i><sub>fwd</sub>(<i>x</i>) and <i>f'</i><sub>cen</sub>(<i>x</i>) across normalized frequencies "
        "<i>x</i> in [0.20, 1.00] (step <i>h</i> = 0.05) confirms second-order accuracy across the entire spectrum passband, with errors decreasing monotonically "
        "as <i>g</i>(<i>x</i>) grows smoother at higher frequencies:",
        body_style
    ))
    story.append(Spacer(1, 3))

    p1_grid_table = Table([
        [Paragraph("<b>Freq. x</b>", table_hdr_style), Paragraph("<b>Envelope f(x)</b>", table_hdr_style), Paragraph("<b>Exact f'(x)</b>", table_hdr_style), Paragraph("<b>Forward O(h<super>2</super>)</b>", table_hdr_style), Paragraph("<b>Centered O(h<super>2</super>)</b>", table_hdr_style), Paragraph("<b>|Err<sub>fwd</sub>|</b>", table_hdr_style), Paragraph("<b>|Err<sub>cen</sub>|</b>", table_hdr_style)],
        [Paragraph("0.20", table_cell_style), Paragraph("0.427588", table_cell_style), Paragraph("17.902247", table_cell_style), Paragraph("15.962819", table_cell_style), Paragraph("23.226119", table_cell_style), Paragraph("1.9394e+00", table_cell_style), Paragraph("5.3239e+00", table_cell_style)],
        [Paragraph("0.30", table_cell_style), Paragraph("1.592020", table_cell_style), Paragraph("8.027391", table_cell_style), Paragraph("7.806506", table_cell_style), Paragraph("8.229166", table_cell_style), Paragraph("2.2089e-01", table_cell_style), Paragraph("2.0178e-01", table_cell_style)],
        [Paragraph("0.40", table_cell_style), Paragraph("2.226191", table_cell_style), Paragraph("5.388735", table_cell_style), Paragraph("5.320497", table_cell_style), Paragraph("5.438397", table_cell_style), Paragraph("6.8238e-02", table_cell_style), Paragraph("4.9662e-02", table_cell_style)],
        [Paragraph("<b>0.50</b>", table_cell_style), Paragraph("<b>2.686131</b>", table_cell_style), Paragraph("<b>4.155313</b>", table_cell_style), Paragraph("<b>4.125527</b>", table_cell_style), Paragraph("<b>4.174926</b>", table_cell_style), Paragraph("<b>2.9786e-02</b>", table_cell_style), Paragraph("<b>1.9612e-02</b>", table_cell_style)],
        [Paragraph("0.60", table_cell_style), Paragraph("3.061573", table_cell_style), Paragraph("3.434232", table_cell_style), Paragraph("3.418403", table_cell_style), Paragraph("3.444201", table_cell_style), Paragraph("1.5829e-02", table_cell_style), Paragraph("9.9693e-03", table_cell_style)],
        [Paragraph("0.80", table_cell_style), Paragraph("3.666039", table_cell_style), Paragraph("2.653194", table_cell_style), Paragraph("2.646888", table_cell_style), Paragraph("2.656947", table_cell_style), Paragraph("6.3055e-03", table_cell_style), Paragraph("3.7532e-03", table_cell_style)],
        [Paragraph("1.00", table_cell_style), Paragraph("4.105573", table_cell_style), Paragraph("2.212101", table_cell_style), Paragraph("2.208843", table_cell_style), Paragraph("2.213987", table_cell_style), Paragraph("3.2581e-03", table_cell_style), Paragraph("1.8861e-03", table_cell_style)],
    ], colWidths=[52, 74, 74, 78, 78, 74, 74])
    p1_grid_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))
    story.append(p1_grid_table)
    story.append(Spacer(1, 6))

    if (FIG_DIR / "fig_a2_problem1.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem1.png"), 482, 185,
            "<b>Figure 1:</b> Spectrum envelope f(x) and O(h<super>2</super>) first-derivative approximations (left) and pointwise truncation errors (right, h = 0.05). "
            "At x = 0.5, centered difference achieves ~1.52x smaller error than 3-point forward difference due to its smaller Taylor coefficient (h<super>2</super>/6 vs. h<super>2</super>/3)."
        ))
    story.append(Spacer(1, 6))
    story.append(make_box(
        "<b>Theoretical Truncation Discussion:</b> Although both stencils share asymptotic order O(<i>h</i><super>2</super>), Taylor expansion gives "
        "<i>E</i><sub>fwd</sub> &approx; |(<i>h</i><super>2</super>/3)<i>f'''</i>(0.5)| and <i>E</i><sub>cen</sub> &approx; |(<i>h</i><super>2</super>/6)<i>f'''</i>(0.5)|. "
        "Because <i>f'''</i>(0.5) &approx; 46.8, the theoretical error predictions are (0.0025/3)(46.8) &approx; 0.039 and (0.0025/6)(46.8) &approx; 0.0195, closely matching "
        "the observed errors 0.0298 and 0.0196 and confirming why symmetric centered differencing is preferred whenever interior neighbors are available."
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: PROBLEM 2
    # =========================================================================
    story.append(Paragraph("3. Problem 2: Photometric Stereo Surface Shape Linear System", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=3))
    story.append(make_box(
        "<b>Linear System <i>A</i>x = b:</b> &nbsp;&nbsp; "
        "Row 1: 0.2425 <i>x</i><sub>1</sub> + 0 <i>x</i><sub>2</sub> &minus; 0.9701 <i>x</i><sub>3</sub> = 247 &nbsp;&nbsp;|&nbsp;&nbsp; "
        "Row 2: 0 <i>x</i><sub>1</sub> + 0.2425 <i>x</i><sub>2</sub> &minus; 0.9701 <i>x</i><sub>3</sub> = 248 &nbsp;&nbsp;|&nbsp;&nbsp; "
        "Row 3: &minus;0.2357 <i>x</i><sub>1</sub> &minus; 0.2357 <i>x</i><sub>2</sub> &minus; 0.9428 <i>x</i><sub>3</sub> = 239."
    ))
    story.append(Spacer(1, 3))

    story.append(Paragraph("<b>Parts (a) &amp; (c): Direct Solvers -- Gauss Elimination &amp; Doolittle LU Factorization (SUCCEED)</b>", h2_style))
    story.append(Paragraph(
        "All three leading principal minors of <i>A</i> are non-zero: &Delta;<sub>1</sub> = 0.2425, &Delta;<sub>2</sub> = 0.05880625, and &Delta;<sub>3</sub> = det(<i>A</i>) = &minus;0.16633903 &ne; 0. "
        "Hence <i>A</i> is invertible and admits both Gauss elimination and Doolittle <i>A</i> = <i>LU</i> factorization:<br/>"
        "&bull; <b>Multipliers (<i>L</i>) &amp; Upper Factor (<i>U</i>):</b> <i>l</i><sub>21</sub> = 0, <i>l</i><sub>31</sub> = <i>l</i><sub>32</sub> = &minus;0.2357/0.2425 = &minus;0.9719587629; "
        "<i>U</i><sub>33</sub> = &minus;0.9428 &minus; 2(&minus;0.9719587629)(&minus;0.9701) = &minus;2.8285943918.<br/>"
        "&bull; <b>Forward (<i>Ly</i> = <i>b</i>) &amp; Back Substitution (<i>Ux</i> = <i>y</i>):</b> <b>y</b> = [247, 248, 720.11958763]<super>T</super>, yielding exact solution "
        "(||<i>Ax</i> &minus; <i>b</i>||<sub>&infin;</sub> &lt; 10<super>-13</super>): "
        "<b><i>x</i><sub>1</sub> = 0.1090524582, &nbsp; <i>x</i><sub>2</sub> = 4.2327637984, &nbsp; <i>x</i><sub>3</sub> = &minus;254.5856661982.</b>",
        body_style
    ))

    story.append(Paragraph("<b>Part (b): Cholesky Factorization -- IMPOSSIBLE (Mathematical Justification)</b>", h2_style))
    story.append(Paragraph(
        "Cholesky factorization (<i>A</i> = <i>LL</i><super>T</super>) strictly requires <i>A</i> to be <b>symmetric</b> (<i>A</i> = <i>A</i><super>T</super>) and <b>positive definite</b> (<b>v</b><super>T</super><i>A</i><b>v</b> &gt; 0 for all <b>v</b> &ne; <b>0</b>). "
        "Matrix <i>A</i> violates both conditions: (1) <b>Non-Symmetry:</b> <i>a</i><sub>13</sub> = &minus;0.9701 &ne; <i>a</i><sub>31</sub> = &minus;0.2357 and <i>a</i><sub>23</sub> = &minus;0.9701 &ne; <i>a</i><sub>32</sub> = &minus;0.2357; "
        "(2) <b>Non-Positive-Definiteness:</b> <i>a</i><sub>33</sub> = &minus;0.9428 &lt; 0 and det(<i>A</i>) = &minus;0.166339 &lt; 0, causing complex square-root breakdown in <i>l</i><sub>33</sub> = (&minus;2.8286)<super>1/2</super>. "
        "<i>(Cholesky can only be used indirectly on the SPD normal equations A<super>T</super>Ax = A<super>T</super>b, not on A itself.)</i>",
        body_style
    ))

    story.append(Paragraph("<b>Parts (d) &amp; (e): Jacobi &amp; Gauss-Seidel Iterative Methods -- DIVERGE (Spectral Radius Proof)</b>", h2_style))
    story.append(Paragraph(
        "<i>A</i> violates diagonal dominance in Rows 1 and 2 (|0.2425| &lt; |&minus;0.9701|), and Column 3 dominates every row (0.9701 &gt; 0.2425 and 0.9428 &gt; 0.4714), "
        "so <b>no row permutation can achieve diagonal dominance</b>. Necessary and sufficient convergence requires spectral radius <b>&rho;(<i>T</i>) &lt; 1</b>. "
        "With &alpha; = 0.9701/0.2425 = 4.00041237 and &beta; = 0.2357/0.9428 = 0.25:<br/>"
        "&bull; <b>(d) Jacobi:</b> <i>T</i><sub>J</sub> = &minus;<i>D</i><super>-1</super>(<i>L</i><sub>s</sub>+<i>U</i><sub>s</sub>) satisfies &lambda;(&lambda;<super>2</super> + 2&alpha;&beta;) = 0 &rarr; eigenvalues 0, &plusmn;1.414286<i>i</i> &rarr; "
        "<b>&rho;(<i>T</i><sub>J</sub>) = (2&alpha;&beta;)<super>1/2</super> = 1.414286 &gt; 1 (Diverges!)</b>.<br/>"
        "&bull; <b>(e) Gauss-Seidel:</b> <i>T</i><sub>GS</sub> = &minus;(<i>D</i>+<i>L</i><sub>s</sub>)<super>-1</super><i>U</i><sub>s</sub> has nonzero eigenvalue &lambda; = &minus;2&alpha;&beta; = &minus;2.000206 &rarr; "
        "<b>&rho;(<i>T</i><sub>GS</sub>) = 2.000206 &gt; 1 (Diverges faster, doubling error per step!)</b>. All 6 row permutations either hit zero diagonals or satisfy &rho; &ge; 1.",
        body_style
    ))
    story.append(Spacer(1, 3))

    p2_table = Table([
        [Paragraph("<b>Method</b>", table_hdr_style), Paragraph("<b>Possible?</b>", table_hdr_style), Paragraph("<b>Iter 1 / Metric</b>", table_hdr_style), Paragraph("<b>Iter 4 / Residual</b>", table_hdr_style), Paragraph("<b>Final Outcome &amp; Mathematical Justification</b>", table_hdr_style)],
        [Paragraph("(a) Gauss Elimination", table_cell_left), Paragraph("<b>YES</b>", table_cell_style), Paragraph("det(<i>A</i>) = &minus;0.1663", table_cell_style), Paragraph("||<i>r</i>||<sub>&infin;</sub> &lt; 10<super>-13</super>", table_cell_style), Paragraph("[0.1091, 4.2328, &minus;254.5857]<super>T</super>", table_cell_left)],
        [Paragraph("(b) Cholesky (<i>LL</i><super>T</super>)", table_cell_left), Paragraph("<b>NO</b>", table_cell_style), Paragraph("<i>A</i> &ne; <i>A</i><super>T</super>", table_cell_style), Paragraph("<i>a</i><sub>33</sub> = &minus;0.9428 &lt; 0", table_cell_style), Paragraph("Fails: Non-symmetric &amp; non-positive-definite", table_cell_left)],
        [Paragraph("(c) LU Factorization", table_cell_left), Paragraph("<b>YES</b>", table_cell_style), Paragraph("&Delta;<sub>1,2,3</sub> &ne; 0", table_cell_style), Paragraph("||<i>r</i>||<sub>&infin;</sub> &lt; 10<super>-13</super>", table_cell_style), Paragraph("[0.1091, 4.2328, &minus;254.5857]<super>T</super>", table_cell_left)],
        [Paragraph("(d) Jacobi (<i>X</i><super>0</super>=0)", table_cell_left), Paragraph("<b>NO</b>", table_cell_style), Paragraph("[1018.6, 1022.7, &minus;253.5]", table_cell_style), Paragraph("[&minus;8.58, &minus;4.45, 764.0]", table_cell_style), Paragraph("Diverges exponentially: &rho;(<i>T</i><sub>J</sub>) = 1.4143 &gt; 1", table_cell_left)],
        [Paragraph("(e) Gauss-Seidel (<i>X</i><super>0</super>=0)", table_cell_left), Paragraph("<b>NO</b>", table_cell_style), Paragraph("[1018.6, 1022.7, &minus;763.8]", table_cell_style), Paragraph("[&minus;8150, &minus;8146, 3820]", table_cell_style), Paragraph("Diverges exponentially: &rho;(<i>T</i><sub>GS</sub>) = 2.0002 &gt; 1", table_cell_left)],
    ], colWidths=[96, 52, 98, 96, 162])
    p2_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
    ]))
    story.append(p2_table)
    story.append(Spacer(1, 3))

    if (FIG_DIR / "fig_a2_problem2.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem2.png"), 448, 170,
            "<b>Figure 2:</b> Exponential divergence of Jacobi (&rho; = 1.4143) and Gauss-Seidel (&rho; = 2.0002) starting from X = {0,0,0} (left) versus identical exact solutions from Gauss elimination and Doolittle LU factorization (right)."
        ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 5: PROBLEM 3
    # =========================================================================
    story.append(Paragraph("4. Problem 3: Bridge Rectifier 150 &mu;F Capacitor ODE (Euler &amp; RK2)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
    story.append(make_box(
        "<b>Governing ODE:</b> &nbsp; d<i>v</i>/d<i>t</i> = <i>f</i>(<i>t</i>, <i>v</i>) = (1 / 150&times;10<super>-6</super>) &middot; "
        "[ &minus;0.1 + max{ (|18 cos(120&pi;<i>t</i>)| &minus; 2 &minus; <i>v</i>) / 0.04, 0 } ], &nbsp; <i>v</i>(0) = 0 V.<br/>"
        "Target: Compute <i>v</i>(0.00004 s) with step size <i>h</i> = 0.00002 s (2 steps: <i>t</i><sub>0</sub> = 0 &rarr; <i>t</i><sub>1</sub> = 20 &mu;s &rarr; <i>t</i><sub>2</sub> = 40 &mu;s) via (a) Euler and (b) RK2 (Heun, Midpoint, Ralston)."
    ))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Step-by-Step Hand Calculations:</b> At (<i>t</i><sub>0</sub> = 0, <i>v</i><sub>0</sub> = 0), |18 cos(0)| &minus; 2 = 16 V, so diode current is 16/0.04 = 400 A and initial slope is "
        "<i>k</i><sub>1</sub> = <i>f</i>(0,0) = 399.9 / (150&times;10<super>-6</super>) = <b>2,666,000 V/s</b>. Whenever a trial voltage exceeds |18 cos(120&pi;<i>t</i>)| &minus; 2 &approx; 16 V, "
        "the bridge rectifier reverse-biases (max = 0), clamping the slope to constant load discharge <i>f</i> = &minus;0.1 / (150&times;10<super>-6</super>) = <b>&minus;666.6667 V/s</b>:<br/>"
        "&bull; <b>(a) Euler:</b> <i>v</i><sub>1</sub> = 0 + 0.00002(2,666,000) = 53.320000 V; Step 2: <i>k</i><sub>1</sub> = &minus;666.6667 &rarr; <b><i>v</i>(0.00004) = 53.306667 V</b>.<br/>"
        "&bull; <b>(b1) RK2 Heun (<i>a</i><sub>1</sub>=1/2, <i>a</i><sub>2</sub>=1/2, <i>p</i><sub>1</sub>=1):</b> Step 1: <i>k</i><sub>2</sub> = <i>f</i>(20 &mu;s, 53.32) = &minus;666.6667 &rarr; <i>v</i><sub>1</sub> = 26.653333 V; "
        "Step 2: <i>k</i><sub>1</sub> = <i>k</i><sub>2</sub> = &minus;666.6667 &rarr; <b><i>v</i>(0.00004) = 26.640000 V</b>.<br/>"
        "&bull; <b>(b2) RK2 Midpoint (<i>a</i><sub>1</sub>=0, <i>a</i><sub>2</sub>=1, <i>p</i><sub>1</sub>=1/2):</b> Step 1 midpoint <i>v</i> = 26.66 V &gt; 16 V &rarr; <i>k</i><sub>2</sub> = &minus;666.6667 &rarr; <i>v</i><sub>1</sub> = &minus;0.013333 V; "
        "Step 2: <i>k</i><sub>1</sub> = 2,668,136.95, midpoint <i>v</i> = 26.668 V &gt; 16 V &rarr; <i>k</i><sub>2</sub> = &minus;666.6667 &rarr; <b><i>v</i>(0.00004) = &minus;0.026667 V</b>.<br/>"
        "&bull; <b>(b3) RK2 Ralston (<i>a</i><sub>1</sub>=1/3, <i>a</i><sub>2</sub>=2/3, <i>p</i><sub>1</sub>=3/4):</b> Step 1 trial <i>v</i> = 39.99 V &gt; 16 V &rarr; <i>k</i><sub>2</sub> = &minus;666.6667 &rarr; <i>v</i><sub>1</sub> = 17.764444 V; "
        "Step 2: <i>k</i><sub>1</sub> = <i>k</i><sub>2</sub> = &minus;666.6667 &rarr; <b><i>v</i>(0.00004) = 17.751111 V</b>.",
        body_style
    ))
    story.append(Spacer(1, 4))

    p3_table = Table([
        [Paragraph("<b>ODE Method</b>", table_hdr_style), Paragraph("<b>Weights (a<sub>1</sub>, a<sub>2</sub>, p<sub>1</sub>)</b>", table_hdr_style), Paragraph("<b>v(0.00002 s) [V]</b>", table_hdr_style), Paragraph("<b>v(0.00004 s) [V]</b>", table_hdr_style), Paragraph("<b>|Error vs. Exact 15.9741 V|</b>", table_hdr_style)],
        [Paragraph("Euler's Method [Part a]", table_cell_left), Paragraph("(1, 0, --)", table_cell_style), Paragraph("53.320000", table_cell_style), Paragraph("<b>53.306667 V</b>", table_cell_style), Paragraph("37.3325 V (Overshoot)", table_cell_style)],
        [Paragraph("RK2 Heun's Method [Part b]", table_cell_left), Paragraph("(1/2, 1/2, 1)", table_cell_style), Paragraph("26.653333", table_cell_style), Paragraph("<b>26.640000 V</b>", table_cell_style), Paragraph("10.6659 V", table_cell_style)],
        [Paragraph("RK2 Midpoint Method [Part b]", table_cell_left), Paragraph("(0, 1, 1/2)", table_cell_style), Paragraph("&minus;0.013333", table_cell_style), Paragraph("<b>&minus;0.026667 V</b>", table_cell_style), Paragraph("16.0008 V (Diode Cutoff)", table_cell_style)],
        [Paragraph("RK2 Ralston's Method [Part b]", table_cell_left), Paragraph("(1/3, 2/3, 3/4)", table_cell_style), Paragraph("17.764444", table_cell_style), Paragraph("<b>17.751111 V</b>", table_cell_style), Paragraph("<b>1.7770 V (Most Accurate)</b>", table_cell_style)],
    ], colWidths=[126, 86, 92, 96, 104])
    p3_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))
    story.append(p3_table)
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Engineering Stiffness Insight:</b> During diode conduction, the charging RC time constant is &tau; = <i>R</i>&middot;<i>C</i> = 0.04 &times; 150 &mu;F = <b>6 &mu;s</b>, "
        "which is smaller than <i>h</i> = 20 &mu;s (&gt; 2&tau;). Consequently, explicit predictor steps overshoot the 16 V conduction threshold; Ralston's 1/3--2/3 weighting best balances initial charging against diode cutoff.",
        body_style
    ))
    story.append(Spacer(1, 4))

    if (FIG_DIR / "fig_a2_problem3.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem3.png"), 475, 180,
            "<b>Figure 3:</b> Capacitor charging trajectories for Euler, Heun, Midpoint, and Ralston RK2 at h = 20 &mu;s versus exact reference v(40 &mu;s) = 15.9741 V."
        ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 6: PROBLEM 4
    # =========================================================================
    story.append(Paragraph("5. Problem 4: Classical Fourth-Order Runge-Kutta (RK4) on Singular IVP", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
    story.append(Paragraph(
        "We integrate <i>x'</i> = <i>f</i>(<i>t</i>, <i>x</i>) = <i>x</i>/<i>t</i> + <i>t</i> sec(<i>x</i>/<i>t</i>) on [0, 1] with <i>x</i>(0) = 0, <i>f</i>(0,0) = 0, and exact binary step "
        "<i>h</i> = 2<super>-7</super> = 0.0078125 (<i>N</i> = 128 steps) via classical RK4: <i>x</i><sub>i+1</sub> = <i>x</i><sub>i</sub> + (<i>h</i>/6)(<i>k</i><sub>1</sub> + 2<i>k</i><sub>2</sub> + 2<i>k</i><sub>3</sub> + <i>k</i><sub>4</sub>). "
        "Comparing against the analytical solution <i>x</i>(<i>t</i>) = <i>t</i> arcsin <i>t</i> reveals two classic numerical phenomena:<br/>"
        "1. <b>Non-Lipschitz Origin Ray Effect (<i>t</i> = 0):</b> Along rays <i>x</i> = <i>mt</i>, lim<sub>t&rarr;0</sub> <i>f</i>(<i>t</i>, <i>mt</i>) = <i>m</i>. On Step 1, <i>k</i><sub>1</sub> = 0 probes <i>k</i><sub>2</sub> along <i>x</i> = 0, "
        "giving <i>x</i><sub>1</sub> &approx; (5/6)<i>h</i><super>2</super> instead of <i>h</i><super>2</super> (initial error <i>h</i><super>2</super>/6 = 1.017 &times; 10<super>-5</super> that grows linearly via homogeneous mode <i>x'</i> = <i>x</i>/<i>t</i>).<br/>"
        "2. <b>Endpoint Derivative Singularity (<i>t</i> &rarr; 1<super>&minus;</super>):</b> Exact slope <i>x'</i>(<i>t</i>) = arcsin <i>t</i> + <i>t</i>/(1&minus;<i>t</i><super>2</super>)<super>1/2</super> &rarr; +&infin; as <i>t</i> &rarr; 1<super>&minus;</super> "
        "because sec(<i>x</i>/<i>t</i>) &rarr; sec(&pi;/2), elevating the final-step error at <i>t</i> = 1 to 5.167 &times; 10<super>-2</super>.",
        body_style
    ))
    story.append(Spacer(1, 4))

    p4_table = Table([
        [Paragraph("<b>Step i</b>", table_hdr_style), Paragraph("<b>Time t<sub>i</sub></b>", table_hdr_style), Paragraph("<b>RK4 x<sub>i</sub></b>", table_hdr_style), Paragraph("<b>Exact t<sub>i</sub> arcsin(t<sub>i</sub>)</b>", table_hdr_style), Paragraph("<b>Absolute Error |e<sub>i</sub>|</b>", table_hdr_style)],
        [Paragraph("1", table_cell_style), Paragraph("0.0078125", table_cell_style), Paragraph("0.0000508631", table_cell_style), Paragraph("0.0000610358", table_cell_style), Paragraph("1.0173 &times; 10<super>-5</super>", table_cell_style)],
        [Paragraph("32", table_cell_style), Paragraph("0.2500000", table_cell_style), Paragraph("0.0628223126", table_cell_style), Paragraph("0.0631700638", table_cell_style), Paragraph("3.4775 &times; 10<super>-4</super>", table_cell_style)],
        [Paragraph("64", table_cell_style), Paragraph("0.5000000", table_cell_style), Paragraph("0.2610220000", table_cell_style), Paragraph("0.2617993878", table_cell_style), Paragraph("7.7739 &times; 10<super>-4</super>", table_cell_style)],
        [Paragraph("96", table_cell_style), Paragraph("0.7500000", table_cell_style), Paragraph("0.6345208735", table_cell_style), Paragraph("0.6360465592", table_cell_style), Paragraph("1.5257 &times; 10<super>-3</super>", table_cell_style)],
        [Paragraph("127", table_cell_style), Paragraph("0.9921875", table_cell_style), Paragraph("1.4241394647", table_cell_style), Paragraph("1.4344201563", table_cell_style), Paragraph("1.0281 &times; 10<super>-2</super>", table_cell_style)],
        [Paragraph("128", table_cell_style), Paragraph("<b>1.0000000</b>", table_cell_style), Paragraph("<b>1.5191251205</b>", table_cell_style), Paragraph("<b>1.5707963268 (&pi;/2)</b>", table_cell_style), Paragraph("<b>5.1671 &times; 10<super>-2</super></b>", table_cell_style)],
    ], colWidths=[56, 86, 118, 134, 110])
    p4_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))
    story.append(p4_table)
    story.append(Spacer(1, 4))

    if (FIG_DIR / "fig_a2_problem4.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem4.png"), 475, 182,
            "<b>Figure 4:</b> Classical RK4 numerical trajectory versus exact x(t) = t arcsin t on [0, 1] (left) and pointwise absolute error profile (right, h = 2<super>-7</super>)."
        ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 7: PROBLEM 5 & PROBLEM 6 NOTE
    # =========================================================================
    story.append(Paragraph("6. Problem 5: Two-Path M/M/1 Network Delay Convexity &amp; Newton Optimization", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
    story.append(Paragraph(
        "<b>Part (a) Symbolic Gradient, Hessian Matrix &amp; Convexity:</b> For <i>F</i>(<i>x</i><sub>1,1</sub>, <i>x</i><sub>1,2</sub>) = (1/<i>H</i>)[ <i>x</i><sub>1,1</sub>/(<i>c</i><sub>1</sub>&minus;<i>x</i><sub>1,1</sub>) + "
        "<i>x</i><sub>1,2</sub>/(<i>c</i><sub>2</sub>&minus;<i>x</i><sub>1,2</sub>) + <i>x</i><sub>1,2</sub><i>D</i><sub>p</sub> ] with <i>c</i><sub>1</sub> = 7 Mbps, <i>c</i><sub>2</sub> = 3 Mbps, and <i>D</i><sub>p</sub> = 0.1:",
        body_style
    ))
    story.append(Spacer(1, 2))
    story.append(make_box(
        "<b>Gradient grad <i>F</i>:</b> &nbsp;&nbsp; [ &nbsp;<i>c</i><sub>1</sub> / (<i>H</i>(<i>c</i><sub>1</sub>&minus;<i>x</i><sub>1,1</sub>)<super>2</super>), &nbsp;&nbsp; "
        "<i>c</i><sub>2</sub> / (<i>H</i>(<i>c</i><sub>2</sub>&minus;<i>x</i><sub>1,2</sub>)<super>2</super>) + <i>D</i><sub>p</sub>/<i>H</i> &nbsp;]<super>T</super><br/>"
        "<b>Symbolic Hessian:</b> &nbsp;&nbsp; <b>H</b><sub>F</sub>(<i>x</i><sub>1,1</sub>, <i>x</i><sub>1,2</sub>) = "
        "diag( &nbsp;<b>2<i>c</i><sub>1</sub> / [ <i>H</i>(<i>c</i><sub>1</sub>&minus;<i>x</i><sub>1,1</sub>)<super>3</super> ]</b>, &nbsp;&nbsp; "
        "<b>2<i>c</i><sub>2</sub> / [ <i>H</i>(<i>c</i><sub>2</sub>&minus;<i>x</i><sub>1,2</sub>)<super>3</super> ]</b> &nbsp;) "
        "= (1/<i>H</i>) diag( 14/(7&minus;<i>x</i><sub>1,1</sub>)<super>3</super>, &nbsp; 6/(3&minus;<i>x</i><sub>1,2</sub>)<super>3</super> )"
    ))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Positive Definiteness &amp; Convexity Conclusion:</b> On the physically stable M/M/1 operating domain (<i>H</i> &gt; 0, 0 &le; <i>x</i><sub>1,1</sub> &lt; <i>c</i><sub>1</sub> = 7, "
        "0 &le; <i>x</i><sub>1,2</sub> &lt; <i>c</i><sub>2</sub> = 3), both (<i>c</i><sub>1</sub>&minus;<i>x</i><sub>1,1</sub>)<super>3</super> &gt; 0 and (<i>c</i><sub>2</sub>&minus;<i>x</i><sub>1,2</sub>)<super>3</super> &gt; 0. "
        "Hence both diagonal eigenvalues &lambda;<sub>1</sub>, &lambda;<sub>2</sub> &gt; 0 (and Sylvester leading minors &Delta;<sub>1</sub> &gt; 0, &Delta;<sub>2</sub> = &lambda;<sub>1</sub>&lambda;<sub>2</sub> &gt; 0), proving "
        "<b>H<sub>F</sub> is strictly positive definite</b> on the convex feasible region. Therefore <b><i>F</i> is strictly convex</b>, guaranteeing that any stationary point satisfying "
        "<i>x</i><sub>1,1</sub> + <i>x</i><sub>1,2</sub> = <i>H</i> is the <b>unique global minimum</b>.<br/><br/>"
        "<b>Part (b) Newton's Method for Optimal Link Loads (<i>H</i> = 5 Mbps):</b> Enforcing <i>x</i><sub>1,2</sub> = 5 &minus; <i>x</i><sub>1,1</sub> (feasible interval 2 &lt; <i>x</i><sub>1,1</sub> &le; 5) "
        "via the KKT Lagrange-Newton system (equivalently minimizing &phi;(<i>x</i><sub>1,1</sub>) = <i>F</i>(<i>x</i><sub>1,1</sub>, 5&minus;<i>x</i><sub>1,1</sub>) via &Delta;<i>x</i><sub>1,1</sub> = &minus;&phi;' / &phi;'' = "
        "&minus;(&part;<i>F</i>/&part;<i>x</i><sub>1,1</sub> &minus; &part;<i>F</i>/&part;<i>x</i><sub>1,2</sub>) / (<i>H</i><sub>11</sub> + <i>H</i><sub>22</sub>)) from initial midpoint (3.5, 1.5) Mbps converges quadratically in 5 iterations:",
        body_style
    ))
    story.append(Spacer(1, 3))

    p5_table = Table([
        [Paragraph("<b>Iter k</b>", table_hdr_style), Paragraph("<b>Link 1 x<sub>1,1</sub> [Mbps]</b>", table_hdr_style), Paragraph("<b>Link 2 x<sub>1,2</sub> [Mbps]</b>", table_hdr_style), Paragraph("<b>Network Delay F(x)</b>", table_hdr_style), Paragraph("<b>KKT Residual |&phi;'|</b>", table_hdr_style), Paragraph("<b>Newton Step |&Delta;x<sub>1,1</sub>|</b>", table_hdr_style)],
        [Paragraph("0", table_cell_style), Paragraph("3.5000000000", table_cell_style), Paragraph("1.5000000000", table_cell_style), Paragraph("0.4300000000", table_cell_style), Paragraph("1.7238 &times; 10<super>-1</super>", table_cell_style), Paragraph("4.0959 &times; 10<super>-1</super>", table_cell_style)],
        [Paragraph("1", table_cell_style), Paragraph("3.9095905172", table_cell_style), Paragraph("1.0904094828", table_cell_style), Paragraph("0.3890260778", table_cell_style), Paragraph("3.7953 &times; 10<super>-2</super>", table_cell_style), Paragraph("1.4204 &times; 10<super>-1</super>", table_cell_style)],
        [Paragraph("2", table_cell_style), Paragraph("4.0516307587", table_cell_style), Paragraph("0.9483692413", table_cell_style), Paragraph("0.3862564316", table_cell_style), Paragraph("1.4940 &times; 10<super>-3</super>", table_cell_style), Paragraph("6.0190 &times; 10<super>-3</super>", table_cell_style)],
        [Paragraph("3", table_cell_style), Paragraph("4.0576498000", table_cell_style), Paragraph("0.9423502000", table_cell_style), Paragraph("0.3862519322", table_cell_style), Paragraph("1.6472 &times; 10<super>-6</super>", table_cell_style), Paragraph("6.6512 &times; 10<super>-6</super>", table_cell_style)],
        [Paragraph("4", table_cell_style), Paragraph("4.0576564512", table_cell_style), Paragraph("0.9423435488", table_cell_style), Paragraph("0.3862519322", table_cell_style), Paragraph("1.9631 &times; 10<super>-12</super>", table_cell_style), Paragraph("7.9267 &times; 10<super>-12</super>", table_cell_style)],
        [Paragraph("5 (Opt)", table_cell_style), Paragraph("<b>4.0576564512</b>", table_cell_style), Paragraph("<b>0.9423435488</b>", table_cell_style), Paragraph("<b>0.3862519322</b>", table_cell_style), Paragraph("<b>5.5511 &times; 10<super>-17</super></b>", table_cell_style), Paragraph("<b>2.2414 &times; 10<super>-16</super></b>", table_cell_style)],
    ], colWidths=[48, 98, 98, 96, 82, 82])
    p5_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
    ]))
    story.append(p5_table)
    story.append(Spacer(1, 3))

    if (FIG_DIR / "fig_a2_problem5.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem5.png"), 465, 172,
            "<b>Figure 5:</b> Strictly convex M/M/1 network delay curve with Newton iterates converging to x* = (4.0577, 0.9423) Mbps and F* = 0.3863 (left) and quadratic residual decay (right)."
        ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 8: PROBLEM 6 -- MATHEMATICAL FORMULATION, EXP 1 & EXP 2
    # =========================================================================
    e1, e2, e3, e4, e5, ft = p6["exp1"], p6["exp2"], p6["exp3"], p6["exp4"], p6["exp5"], p6["final_test"]

    story.append(Paragraph("7. Problem 6 (Bonus): Multi-Layer Regression &amp; Gradient Optimization on MNIST", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=3))
    story.append(make_box(
        "<b>Dataset &amp; Preprocessing Protocol (Strict Ordering):</b> The <code>mnist_784</code> dataset (70,000 grayscale 28&times;28 images, 784 features, zero missing/NaN values) "
        "is split <b>before</b> normalization into <b>50,000 train</b> + <b>10,000 stratified validation</b> (from the first 60,000) and <b>10,000 held-out test</b> images (evaluated ONCE at the end), "
        "plus a stratified <b>5,000-image subset</b> for Full-Batch GD vs. Mini-Batch SGD. Each split is scaled independently by 1/255 into [0, 1].<br/>"
        "<b>Forward Pass &amp; MSE Backpropagation:</b> For hidden layers <i>l</i> = 1,...,<i>L</i>&minus;1, <b>Z</b><super>(l)</super> = <b>H</b><super>(l&minus;1)</super><b>W</b><super>(l)</super> + <b>b</b><super>(l)</super> "
        "and <b>H</b><super>(l)</super> = &sigma;(<b>Z</b><super>(l)</super>) (ReLU or tanh), with linear output <b>Y</b><sub>hat</sub> = <b>Z</b><super>(L)</super>. "
        "Minimizing J = (1 / (<i>B k</i>)) ||<b>Y</b><sub>hat</sub> &minus; <b>Y</b>||<sub>F</sub><super>2</super> + (&lambda;/2)&Sigma;||<b>W</b><super>(l)</super>||<sub>F</sub><super>2</super> yields "
        "&delta;<super>(L)</super> = (2/(<i>B k</i>))(<b>Y</b><sub>hat</sub> &minus; <b>Y</b>), &part;J/&part;<b>W</b><super>(l)</super> = (<b>H</b><super>(l&minus;1)</super>)<super>T</super>&delta;<super>(l)</super> + &lambda;<b>W</b><super>(l)</super>, "
        "and &delta;<super>(l&minus;1)</super> = (&delta;<super>(l)</super>(<b>W</b><super>(l)</super>)<super>T</super>) &middot; &sigma;'(<b>Z</b><super>(l&minus;1)</super>)."
    ))
    story.append(Spacer(1, 3))

    story.append(Paragraph("<b>Experiments 1 &amp; 2: Optimization Regimes (SGD vs. Full-Batch GD) and Target Formulations</b>", h2_style))
    p6_e12_table = Table([
        [Paragraph("<b>Experiment &amp; Setup</b>", table_hdr_style), Paragraph("<b>Architecture &amp; Batch B</b>", table_hdr_style), Paragraph("<b>Grad Steps</b>", table_hdr_style), Paragraph("<b>Val MSE</b>", table_hdr_style), Paragraph("<b>Val Accuracy</b>", table_hdr_style), Paragraph("<b>Time [s]</b>", table_hdr_style)],
        [Paragraph("Exp 1: Mini-Batch SGD (5k, 35 ep)", table_cell_left), Paragraph("[784, 128, 10] ReLU, B=64", table_cell_style), Paragraph(f"{e1['sgd_mlp']['total_steps']}", table_cell_style), Paragraph(f"{e1['sgd_mlp']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"<b>{e1['sgd_mlp']['final_val_acc']*100:.2f} %</b>", table_cell_style), Paragraph(f"{e1['sgd_mlp']['elapsed_s']:.2f}", table_cell_style)],
        [Paragraph("Exp 1: Full-Batch GD (5k, 35 ep)", table_cell_left), Paragraph("[784, 128, 10] ReLU, B=5000", table_cell_style), Paragraph(f"{e1['gd_mlp']['total_steps']}", table_cell_style), Paragraph(f"{e1['gd_mlp']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e1['gd_mlp']['final_val_acc']*100:.2f} %", table_cell_style), Paragraph(f"{e1['gd_mlp']['elapsed_s']:.2f}", table_cell_style)],
        [Paragraph("Exp 1: Linear SGD vs. GD (5k)", table_cell_left), Paragraph("[784, 10] B=64 / B=5000", table_cell_style), Paragraph(f"{e1['sgd_lin']['total_steps']} / {e1['gd_lin']['total_steps']}", table_cell_style), Paragraph(f"{e1['sgd_lin']['final_val_mse']:.4f} / {e1['gd_lin']['final_val_mse']:.4f}", table_cell_style), Paragraph(f"{e1['sgd_lin']['final_val_acc']*100:.2f}% / {e1['gd_lin']['final_val_acc']*100:.2f}%", table_cell_style), Paragraph(f"{e1['sgd_lin']['elapsed_s']:.2f} / {e1['gd_lin']['elapsed_s']:.2f}", table_cell_style)],
        [Paragraph("Exp 2: Form. A One-Hot (50k, 15 ep)", table_cell_left), Paragraph("[784, 10] / [784, 128, 10]", table_cell_style), Paragraph("11730 each", table_cell_style), Paragraph(f"{e2['lin_oh']['final_val_mse']:.4f} / {e2['mlp_oh']['final_val_mse']:.4f}", table_cell_style), Paragraph(f"<b>{e2['lin_oh']['final_val_acc']*100:.2f}% / {e2['mlp_oh']['final_val_acc']*100:.2f}%</b>", table_cell_style), Paragraph(f"{e2['lin_oh']['elapsed_s']:.1f} / {e2['mlp_oh']['elapsed_s']:.1f}", table_cell_style)],
        [Paragraph("Exp 2: Form. B Scalar (50k, 15 ep)", table_cell_left), Paragraph("[784, 1] / [784, 128, 1]", table_cell_style), Paragraph("11730 each", table_cell_style), Paragraph(f"{e2['lin_sc']['final_val_mse']:.4f} / {e2['mlp_sc']['final_val_mse']:.4f}", table_cell_style), Paragraph(f"{e2['lin_sc']['final_val_acc']*100:.2f}% / {e2['mlp_sc']['final_val_acc']*100:.2f}%", table_cell_style), Paragraph(f"{e2['lin_sc']['elapsed_s']:.1f} / {e2['mlp_sc']['elapsed_s']:.1f}", table_cell_style)],
    ], colWidths=[126, 114, 60, 74, 82, 48])
    p6_e12_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.3),
    ]))
    story.append(p6_e12_table)
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "<b>Key Observations (Exp 1 &amp; 2):</b> On the 5,000 subset over 35 epochs, Mini-Batch SGD (<i>B</i>=64) executes <b>2,765 updates</b> versus only <b>35 deterministic updates</b> for Full-Batch GD, "
        "reaching <b>92.68%</b> vs. <b>61.55%</b> validation accuracy. In Experiment 2, Formulation A (10D one-hot MSE) dramatically beats Formulation B (1D scalar MSE: <b>95.61% vs. 58.85%</b>) "
        "because scalar regression forces an artificial ordinal metric among unrelated digits (e.g., predicting 4.5 averages digits 0 and 9).",
        body_style
    ))
    story.append(Spacer(1, 3))

    if (FIG_DIR / "fig_a2_problem6_optim.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem6_optim.png"), 495, 152,
            "<b>Figure 6:</b> Exp 1 Mini-Batch SGD vs. Full-Batch GD validation MSE (left) and accuracy (center) on 5,000 images, and Exp 2 One-Hot vs. Scalar MSE comparison (right)."
        ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 9: PROBLEM 6 -- EXP 3 (DEPTH/ACTIVATION/LR) & EXP 4 (WEIGHT DECAY)
    # =========================================================================
    story.append(Paragraph("<b>Experiments 3 &amp; 4: Network Depth, Hidden Nonlinearities, Learning Rate &amp; Regularization</b>", h2_style))
    p6_e3_table = Table([
        [Paragraph("<b>Architecture / Activation (50k, 18 ep)</b>", table_hdr_style), Paragraph("<b>Val MSE</b>", table_hdr_style), Paragraph("<b>Best Val Acc</b>", table_hdr_style), Paragraph("<b>LR Sweep (&alpha;, 10 ep)</b>", table_hdr_style), Paragraph("<b>Best Val Acc</b>", table_hdr_style), Paragraph("<b>Status</b>", table_hdr_style)],
        [Paragraph("0-Hidden Linear [784, 10]", table_cell_left), Paragraph(f"{e3['arch_0_lin']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e3['arch_0_lin']['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("&alpha; = 0.01", table_cell_style), Paragraph(f"{e3['lr_sweep'][0]['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("Slow conv.", table_cell_style)],
        [Paragraph("1-Hidden ReLU [784, 128, 10]", table_cell_left), Paragraph(f"{e3['arch_1_relu']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e3['arch_1_relu']['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("&alpha; = 0.05", table_cell_style), Paragraph(f"{e3['lr_sweep'][1]['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("Stable", table_cell_style)],
        [Paragraph("1-Hidden Tanh [784, 128, 10]", table_cell_left), Paragraph(f"{e3['arch_1_tanh']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e3['arch_1_tanh']['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("&alpha; = 0.20", table_cell_style), Paragraph(f"{e3['lr_sweep'][2]['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("Good", table_cell_style)],
        [Paragraph("2-Hidden ReLU [784, 128, 64, 10]", table_cell_left), Paragraph(f"{e3['arch_2_relu']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"<b>{e3['arch_2_relu']['best_val_acc']*100:.2f} %</b>", table_cell_style), Paragraph("&alpha; = 0.50", table_cell_style), Paragraph(f"<b>{e3['lr_sweep'][3]['best_val_acc']*100:.2f} %</b>", table_cell_style), Paragraph("Fastest stable", table_cell_style)],
        [Paragraph("2-Hidden Tanh [784, 128, 64, 10]", table_cell_left), Paragraph(f"{e3['arch_2_tanh']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e3['arch_2_tanh']['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("&alpha; = 2.00", table_cell_style), Paragraph(f"{e3['lr_sweep'][4]['best_val_acc']*100:.2f} %", table_cell_style), Paragraph("<b>Diverged (NaN)</b>", table_cell_style)],
    ], colWidths=[144, 62, 68, 86, 68, 76])
    p6_e3_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.3),
    ]))
    story.append(p6_e3_table)
    story.append(Spacer(1, 4))

    wd_rows = [[Paragraph("<b>Weight Decay &lambda; (15 ep)</b>", table_hdr_style), Paragraph("<b>Train Acc</b>", table_hdr_style), Paragraph("<b>Val Acc</b>", table_hdr_style), Paragraph("<b>Gen. Gap (Train &minus; Val)</b>", table_hdr_style), Paragraph("<b>||W||<sub>F</sub> Norm</b>", table_hdr_style), Paragraph("<b>Regime Assessment</b>", table_hdr_style)]]
    wd_notes = ["Baseline (no penalty)", "Optimal generalization", "Mild shrinkage", "Slight underfit", "Heavy underfit"]
    for item, note in zip(e4["wd_sweep"], wd_notes):
        wd_str = f"{item['weight_decay']:.0e}" if item["weight_decay"] > 0 else "0 (Unregularized)"
        wd_rows.append([
            Paragraph(wd_str, table_cell_style),
            Paragraph(f"{item['final_train_acc']*100:.2f} %", table_cell_style),
            Paragraph(f"<b>{item['final_val_acc']*100:.2f} %</b>" if item["weight_decay"] == 1e-4 else f"{item['final_val_acc']*100:.2f} %", table_cell_style),
            Paragraph(f"{item['gen_gap_acc']*100:+.2f} %", table_cell_style),
            Paragraph(f"{item['weight_norm']:.2f}", table_cell_style),
            Paragraph(note, table_cell_left),
        ])
    p6_e4_table = Table(wd_rows, colWidths=[96, 66, 66, 98, 68, 110])
    p6_e4_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.3),
    ]))
    story.append(p6_e4_table)
    story.append(Spacer(1, 4))

    if (FIG_DIR / "fig_a2_problem6_arch_reg.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem6_arch_reg.png"), 495, 152,
            "<b>Figure 7:</b> Exp 3a network depth &amp; activation curves (left), Exp 3b learning-rate stability threshold (center), and Exp 4 L2 weight-decay accuracy &amp; generalization gap (right)."
        ))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Key Observations (Exp 3 &amp; 4):</b> Adding hidden layers lifts accuracy from <b>84.98%</b> (0-hidden convex linear) to <b>95.71%</b> (1-hidden ReLU) and <b>96.68%</b> (2-hidden ReLU), "
        "outperforming tanh (+1.32% at 2 layers) due to non-saturating gradients. Learning rate &alpha; = 0.50 accelerates convergence (96.86% in 10 ep), while &alpha; = 2.00 exceeds the Lipschitz stability limit and diverges. "
        "Moderate L2 decay (&lambda; = 10<super>-4</super>) reduces ||<b>W</b>||<sub>F</sub> from 19.98 to 16.16, narrows the train-val gap (+0.82% &rarr; +0.64%), and raises validation accuracy to <b>96.38%</b>; excessive decay (&lambda; = 5&times;10<super>-3</super>) causes underfitting (89.28%).",
        body_style
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 10: PROBLEM 6 -- EXP 5 (BONUS) & FINAL HELD-OUT TEST EVALUATION
    # =========================================================================
    story.append(Paragraph("<b>Experiment 5 (Bonus) &amp; Final Evaluation on Untouched 10,000 Held-Out Test Images</b>", h2_style))
    story.append(Paragraph(
        "To verify implementation correctness and earn the bonus comparison criteria, we compared: (1) our <b>First-Principles NumPy MLP</b> vs. <b>PyTorch Autograd</b> from identical initial weights, "
        "(2) iterative 0-layer SGD vs. the <b>Analytical Closed-Form Ridge Normal Equations</b> <b>W</b>* = (<b>X</b><sub>aug</sub><super>T</super><b>X</b><sub>aug</sub> + (<i>Nk</i>&lambda;/2)<b>R</b>)<super>&minus;1</super><b>X</b><sub>aug</sub><super>T</super><b>Y</b>, "
        "and (3) a creative <b>SGD + Momentum (&beta;=0.9) + Cosine Annealing LR</b> upgrade in pure NumPy:",
        body_style
    ))
    story.append(Spacer(1, 3))

    p6_e5_table = Table([
        [Paragraph("<b>Model / Implementation Method</b>", table_hdr_style), Paragraph("<b>Val MSE</b>", table_hdr_style), Paragraph("<b>Val Accuracy</b>", table_hdr_style), Paragraph("<b>Test MSE (10k)</b>", table_hdr_style), Paragraph("<b>Test Accuracy (10k)</b>", table_hdr_style)],
        [Paragraph("Pure NumPy Vanilla SGD [784,128,64,10] (12 ep)", table_cell_left), Paragraph(f"{e5['numpy_vanilla']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e5['numpy_vanilla']['final_val_acc']*100:.2f} %", table_cell_style), Paragraph("-- (Parity bench)", table_cell_style), Paragraph("-- (Parity bench)", table_cell_style)],
        [Paragraph("PyTorch Autograd + optim.SGD [784,128,64,10] (12 ep)", table_cell_left), Paragraph(f"{e5['pytorch_vanilla']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e5['pytorch_vanilla']['final_val_acc']*100:.2f} %", table_cell_style), Paragraph("-- (Parity bench)", table_cell_style), Paragraph("-- (Parity bench)", table_cell_style)],
        [Paragraph("0-Layer Linear SGD [784, 10] (18 ep)", table_cell_left), Paragraph(f"{e3['arch_0_lin']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e3['arch_0_lin']['best_val_acc']*100:.2f} %", table_cell_style), Paragraph(f"{ft['linear_sgd']['test_mse']:.5f}", table_cell_style), Paragraph(f"{ft['linear_sgd']['test_acc']*100:.2f} %", table_cell_style)],
        [Paragraph("0-Layer Analytical Closed-Form Ridge [784, 10]", table_cell_left), Paragraph(f"{e5['closed_form_ridge']['val_mse']:.5f}", table_cell_style), Paragraph(f"{e5['closed_form_ridge']['val_acc']*100:.2f} %", table_cell_style), Paragraph(f"{ft['linear_ridge']['test_mse']:.5f}", table_cell_style), Paragraph(f"{ft['linear_ridge']['test_acc']*100:.2f} %", table_cell_style)],
        [Paragraph("1-Layer ReLU MLP [784, 128, 10] (18 ep)", table_cell_left), Paragraph(f"{e3['arch_1_relu']['final_val_mse']:.5f}", table_cell_style), Paragraph(f"{e3['arch_1_relu']['best_val_acc']*100:.2f} %", table_cell_style), Paragraph(f"{ft['mlp_1hidden_relu']['test_mse']:.5f}", table_cell_style), Paragraph(f"{ft['mlp_1hidden_relu']['test_acc']*100:.2f} %", table_cell_style)],
        [Paragraph("<b>Best: NumPy [784,128,64,10] + Mom.(&beta;=0.9) + Cosine LR</b>", table_cell_left), Paragraph(f"<b>{e5['numpy_momentum_cosine']['final_val_mse']:.5f}</b>", table_cell_style), Paragraph(f"<b>{e5['numpy_momentum_cosine']['best_val_acc']*100:.2f} %</b>", table_cell_style), Paragraph(f"<b>{ft['best_mlp']['test_mse']:.5f}</b>", table_cell_style), Paragraph(f"<b>{ft['best_mlp']['test_acc']*100:.2f} %</b>", table_cell_style)],
    ], colWidths=[216, 66, 72, 72, 78])
    p6_e5_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.4),
    ]))
    story.append(p6_e5_table)
    story.append(Spacer(1, 4))

    if (FIG_DIR / "fig_a2_problem6_bonus_test.png").exists():
        story.append(make_figure(
            str(FIG_DIR / "fig_a2_problem6_bonus_test.png"), 495, 158,
            f"<b>Figure 8:</b> NumPy vs. PyTorch parity &amp; Momentum+Cosine convergence (left), Final Held-Out Test Confusion Matrix ({ft['best_mlp']['test_acc']*100:.2f}% accuracy, center), and 28&times;28 Ridge digit templates (right)."
        ))
    story.append(Spacer(1, 4))

    story.append(make_box(
        f"<b>Final Conclusions:</b> (1) Pure NumPy backpropagation matches PyTorch Autograd to <b>0.00000 MSE</b> ({e5['numpy_vanilla']['final_val_mse']:.5f} vs. {e5['pytorch_vanilla']['final_val_mse']:.5f}) "
        f"and <b>0.01% accuracy</b> ({e5['numpy_vanilla']['final_val_acc']*100:.2f}% vs. {e5['pytorch_vanilla']['final_val_acc']*100:.2f}%), mathematically validating every hand-derived gradient. "
        f"(2) Closed-Form Ridge solves the convex [784, 10] MSE surface analytically in {e5['closed_form_ridge']['elapsed_s']:.3f}s (<b>{ft['linear_ridge']['test_acc']*100:.2f}%</b> test accuracy) and produces interpretable spatial digit filters. "
        f"(3) Adding Momentum (&beta;=0.9) and Cosine Annealing LR pushes the 2-hidden-layer pure NumPy MLP to <b>{ft['best_mlp']['test_acc']*100:.2f}%</b> accuracy (MSE = {ft['best_mlp']['test_mse']:.5f}) on the untouched 10,000-image test set.",
        bg='#f0fdf4', border=c_secondary
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Report PDF built successfully: {pdf_filename}")

    final_sub = str(BASE_DIR / "MATH502_Assignment2_Report_Final.pdf")
    shutil.copyfile(pdf_filename, final_sub)
    print(f"Copied final report to {final_sub}")


if __name__ == '__main__':
    build_pdf()
