"""
MATH502 Assignment 2 - Block-by-Block & Line-by-Line MATLAB Code Explanation PDF Generator
German University in Cairo (GUC) - Faculty of IET
Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
"""

import os
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Preformatted
)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Italic', 'C:/Windows/Fonts/ariali.ttf'))
pdfmetrics.registerFont(TTFont('Arial-BoldItalic', 'C:/Windows/Fonts/arialbi.ttf'))
registerFontFamily('Arial', normal='Arial', bold='Arial-Bold', italic='Arial-Italic', boldItalic='Arial-BoldItalic')


class NumberedCanvas(canvas.Canvas):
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
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber > 1:
            self.saveState()
            self.setFont("Arial-Bold", 7.8)
            self.setFillColor(colors.HexColor('#1e3a8a'))
            self.drawString(46, 754, "MATH502: Assignment 2")
            self.setFont("Arial", 7.8)
            self.setFillColor(colors.HexColor('#475569'))
            self.drawString(138, 754, "|   Block-by-Block & Line-by-Line Code Walkthrough (MATLAB + Python)")
            self.drawRightString(566, 754, "Oral Evaluation Prep Guide")

            self.setStrokeColor(colors.HexColor('#cbd5e1'))
            self.setLineWidth(0.65)
            self.line(46, 747, 566, 747)

            self.line(46, 42, 566, 42)
            self.drawString(46, 30, "Mazen Altelbany (64-12371, T-04) & Yahia Talaat (64-3581, T-02)   |   GUC Faculty of IET")
            self.drawRightString(566, 30, f"Page {self._pageNumber} of {page_count}")
            self.restoreState()


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
SUB_DIR = ROOT_DIR / "MATH502_Assignment2_Submission"


def read_lines(script_name):
    path = SUB_DIR / script_name
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read().splitlines()


def slice_numbered_code(all_lines, start_line, end_line):
    out = []
    for ln in range(start_line, min(end_line, len(all_lines)) + 1):
        prefix = f"{ln:03d} | "
        raw = all_lines[ln - 1]
        if len(prefix) + len(raw) <= 98:
            out.append(prefix + raw)
        else:
            wrapped = textwrap.wrap(raw, width=92, subsequent_indent="      ")
            out.append(prefix + wrapped[0])
            for cont in wrapped[1:]:
                out.append("      " + cont)
    return "\n".join(out)


def build_pdf():
    out_pdf = str(BASE_DIR / "MATH502_Assignment2_Line_by_Line_Code_Explanation.pdf")

    doc = SimpleDocTemplate(
        out_pdf,
        pagesize=letter,
        leftMargin=46,
        rightMargin=46,
        topMargin=44,
        bottomMargin=44,
        title="MATH502 Assignment 2 - Block & Line-by-Line Code Explanation",
        author="Mazen Altelbany & Yahia Talaat",
        subject="Detailed MATLAB & Python Code Walkthrough for In-Person Oral Evaluation",
        creator="ReportLab"
    )

    styles = getSampleStyleSheet()
    c_navy   = colors.HexColor('#1e3a8a')
    c_teal   = colors.HexColor('#0d9488')
    c_dark   = colors.HexColor('#0f172a')
    c_slate  = colors.HexColor('#475569')
    c_codebg = colors.HexColor('#f8fafc')
    c_border = colors.HexColor('#cbd5e1')
    c_soft   = colors.HexColor('#eff6ff')
    c_warnbg = colors.HexColor('#fefce8')
    c_warnbd = colors.HexColor('#eab308')

    usable_w = 520

    cover_title = ParagraphStyle('CoverTitle', parent=styles['Normal'], fontName='Arial-Bold', fontSize=20, leading=24, textColor=c_navy, alignment=1)
    cover_sub   = ParagraphStyle('CoverSub', parent=styles['Normal'], fontName='Arial', fontSize=10.5, leading=14.5, textColor=c_slate, alignment=1)
    h1_style    = ParagraphStyle('H1', parent=styles['Normal'], fontName='Arial-Bold', fontSize=13, leading=16, textColor=c_navy, spaceBefore=6, spaceAfter=3, keepWithNext=True)
    h2_style    = ParagraphStyle('H2', parent=styles['Normal'], fontName='Arial-Bold', fontSize=10, leading=13, textColor=c_teal, spaceBefore=6, spaceAfter=2, keepWithNext=True)
    body_style  = ParagraphStyle('Body', parent=styles['Normal'], fontName='Arial', fontSize=8.4, leading=11.6, textColor=c_dark, spaceAfter=3)
    line_style  = ParagraphStyle('LineItem', parent=body_style, fontSize=8.1, leading=11.2, leftIndent=10, spaceAfter=2.2)
    code_style  = ParagraphStyle('CodePre', fontName='Courier', fontSize=6.6, leading=8.4, textColor=c_dark)
    code_hdr    = ParagraphStyle('CodeHdr', fontName='Arial-Bold', fontSize=7.8, leading=10, textColor=c_navy)
    tbl_hdr     = ParagraphStyle('TblHdr', parent=body_style, fontName='Arial-Bold', fontSize=7.8, leading=10, textColor=colors.white, alignment=1)
    tbl_cell    = ParagraphStyle('TblCell', parent=body_style, fontSize=7.7, leading=10.2, textColor=c_dark)
    callout_st  = ParagraphStyle('Callout', parent=body_style, fontSize=8.2, leading=11.4, textColor=c_dark)

    def add_code_block(story, script_name, all_lines, start_ln, end_ln, block_label, chunk=55):
        for cs in range(start_ln, end_ln + 1, chunk):
            ce = min(cs + chunk - 1, end_ln)
            code_txt = slice_numbered_code(all_lines, cs, ce)
            hdr = Paragraph(
                f"<b>{escape(script_name)}</b> &nbsp;|&nbsp; <b>{escape(block_label)}</b> (Lines {cs}--{ce})",
                code_hdr
            )
            pre = Preformatted(code_txt, code_style)
            t = Table([[hdr], [pre]], colWidths=[usable_w])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e2e8f0')),
                ('BACKGROUND', (0, 1), (-1, -1), c_codebg),
                ('BOX', (0, 0), (-1, -1), 0.75, c_border),
                ('LINEBELOW', (0, 0), (-1, 0), 0.75, c_border),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(t)
            story.append(Spacer(1, 3))

    def add_line_table(story, rows):
        """rows = list of (line_ref, explanation_html)"""
        data = [[Paragraph("<b>Line(s)</b>", tbl_hdr), Paragraph("<b>Detailed Mathematical &amp; Algorithmic Explanation</b>", tbl_hdr)]]
        for lref, desc in rows:
            data.append([
                Paragraph(f"<b><code>{escape(lref)}</code></b>", ParagraphStyle('LR', parent=tbl_cell, alignment=1)),
                Paragraph(desc, tbl_cell)
            ])
        t = Table(data, colWidths=[64, usable_w - 64], repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), c_navy),
            ('GRID', (0, 0), (-1, -1), 0.5, c_border),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_codebg]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 2.8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2.8),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(t)
        story.append(Spacer(1, 5))

    def add_box(story, html_txt, bg=c_soft, bd=c_navy):
        t = Table([[Paragraph(html_txt, callout_st)]], colWidths=[usable_w])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), bg),
            ('BOX', (0, 0), (-1, -1), 0.9, bd),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 5))

    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 26))
    story.append(Paragraph("GERMAN UNIVERSITY IN CAIRO (GUC) -- FACULTY OF IET", cover_sub))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=2, color=c_navy, spaceBefore=2, spaceAfter=14))
    story.append(Paragraph("MATH502: NUMERICAL METHODS", ParagraphStyle('CC', parent=cover_sub, fontName='Arial-Bold', fontSize=12, textColor=c_teal)))
    story.append(Spacer(1, 6))
    story.append(Paragraph("ASSIGNMENT 2 CODE EXPLANATION GUIDE", cover_title))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Complete Block-by-Block &amp; Line-by-Line Walkthrough of Every First-Principles MATLAB &amp; Python Script<br/>"
        "Designed for In-Person Individual Oral Evaluation Preparation",
        cover_sub
    ))
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1, color=c_border, spaceBefore=2, spaceAfter=14))

    meta_tbl = Table([
        [Paragraph("<b>Students:</b>", body_style), Paragraph("Mazen Altelbany (ID: 64-12371, T-04) &nbsp;&amp;&nbsp; Yahia Talaat (ID: 64-3581, T-02)", body_style)],
        [Paragraph("<b>Instructor &amp; TA:</b>", body_style), Paragraph("Dr. Mohammad Shehab &nbsp;|&nbsp; Eng. Bahaaeldin Ibrahim", body_style)],
        [Paragraph("<b>Language Policy:</b>", body_style), Paragraph("MATLAB R2026a (Problems 1--5, First-Principles) &amp; Python 3.11 / NumPy / PyTorch (Problem 6)", body_style)],
        [Paragraph("<b>How to Use This PDF:</b>", body_style), Paragraph("Simple setup/print/plot blocks are explained at block level; every mathematical, loop, matrix, ODE, Newton, or neural backprop block is broken down <b>line by line</b> with exact line numbers.", body_style)],
    ], colWidths=[120, usable_w - 120])
    meta_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_codebg),
        ('BOX', (0, 0), (-1, -1), 1, c_navy),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 14))

    toc_tbl = Table([
        [Paragraph("<b>Script File</b>", tbl_hdr), Paragraph("<b>Lines</b>", tbl_hdr), Paragraph("<b>Core Algorithms Explained Line-by-Line</b>", tbl_hdr)],
        [Paragraph("<code>Problem1_Spectrum_Derivatives.m</code>", tbl_cell), Paragraph("167", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Chain/quotient analytical derivatives, 3-point O(h<super>2</super>) forward &amp; 2-point O(h<super>2</super>) centered stencils, real-domain grid loop", tbl_cell)],
        [Paragraph("<code>Problem2_Surface_Shape_LSE.m</code>", tbl_cell), Paragraph("357", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Augmented matrix assembly, Gauss Elimination with Partial Pivoting, Back Substitution, Cholesky symmetry/minor checks, Doolittle LU, Jacobi vs. Gauss-Seidel loops", tbl_cell)],
        [Paragraph("<code>Problem3_Rectifier_Capacitor_ODE.m</code>", tbl_cell), Paragraph("184", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Explicit Euler, RK2 Heun, RK2 Midpoint, RK2 Ralston, 4000-step RK4 reference, piecewise diode-rectifier RHS with explicit if/else", tbl_cell)],
        [Paragraph("<code>Problem4_Singular_IVP_RK4.m</code>", tbl_cell), Paragraph("107", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Exact binary step h = 2<super>-7</super>, classical 4-stage RK4 loop, removable singularity handler f(0,0) = 0, endpoint secant blow-up", tbl_cell)],
        [Paragraph("<code>Problem5_Network_Delay_Optimization.m</code>", tbl_cell), Paragraph("179", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Analytical gradient &amp; 2x2 Hessian handles, Sylvester minor grid verification, 3x3 KKT Lagrange-Newton closed-form elimination loop", tbl_cell)],
        [Paragraph("<code>run_all.m</code>", tbl_cell), Paragraph("29", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Master sequential runner executing Problems 1--5 in a clean MATLAB session", tbl_cell)],
        [Paragraph("<code>Problem6_MNIST_MLP_Regression.py</code>", tbl_cell), Paragraph("644", ParagraphStyle('C', parent=tbl_cell, alignment=1)), Paragraph("Strict MNIST split-before-scaling, first-principles NumPyMLP forward/backward/step (ReLU/Tanh, L2, Momentum, Cosine LR), Ridge normal equations, PyTorch autograd parity &amp; test confusion/F1", tbl_cell)],
    ], colWidths=[186, 44, usable_w - 230])
    toc_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_navy),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_codebg]),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(toc_tbl)
    story.append(PageBreak())

    # =========================================================================
    # SCRIPT 1: Problem1_Spectrum_Derivatives.m
    # =========================================================================
    p1 = read_lines("Problem1_Spectrum_Derivatives.m")
    story.append(Paragraph("1. Walkthrough: Problem1_Spectrum_Derivatives.m (167 Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))

    story.append(Paragraph("Block 1.1 -- Environment Reset &amp; Header Banner (Lines 1--16)", h2_style))
    add_code_block(story, "Problem1_Spectrum_Derivatives.m", p1, 1, 16, "Initialization & Header")
    story.append(Paragraph(
        "<b>Block Explanation:</b> Lines 1--8 are documentation comments stating the problem and the zero-black-box policy. "
        "Line 10 runs three standard MATLAB cleanup commands: <code>clear</code> deletes all variables from workspace memory so stale values cannot corrupt results; "
        "<code>clc</code> clears the Command Window text; and <code>close all</code> closes any open figure windows. Lines 12--15 print a formatted title banner using <code>fprintf</code> (where <code>\\n</code> is a newline).",
        body_style
    ))

    story.append(Paragraph("Block 1.2 -- Analytical Function &amp; Derivative Handles (Lines 17--29) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem1_Spectrum_Derivatives.m", p1, 17, 29, "Analytical Anonymous Functions")
    add_line_table(story, [
        ("Line 19", "<code>ln_pi = log(pi);</code> -- Precomputes the natural logarithm ln(&pi;) &approx; 1.1447298858 once. <b>Important MATLAB trap:</b> in MATLAB, <code>log(x)</code> is the natural logarithm ln(x), whereas base-10 log is <code>log10(x)</code>!"),
        ("Line 21", "<code>g = @(x) ...</code> -- Defines an anonymous function handle for the inner argument g(x) = 50x<super>2</super> + 3 sin(x) &minus; e<super>cos(x)</super> + &pi;<super>2x</super>. All trigonometric functions in MATLAB (<code>sin</code>, <code>cos</code>) operate in <b>radians</b>."),
        ("Line 22", "<code>gp = @(x) ...</code> -- Analytical first derivative g'(x): d(50x<super>2</super>)/dx = 100x; d(3 sin x)/dx = 3 cos x; by chain rule d(&minus;e<super>cos x</super>)/dx = &minus;e<super>cos x</super>(&minus;sin x) = +sin(x)e<super>cos x</super>; and since &pi;<super>2x</super> = e<super>2x ln &pi;</super>, its derivative is 2 ln(&pi;) &pi;<super>2x</super>."),
        ("Lines 23--24", "<code>gpp = @(x) ...</code> -- Analytical second derivative g''(x) (<code>...</code> continues the expression onto line 24): d(100x)/dx = 100; d(3 cos x)/dx = &minus;3 sin x; product + chain rule on sin(x)e<super>cos x</super> gives cos(x)e<super>cos x</super> + sin(x)e<super>cos x</super>(&minus;sin x) = (cos x &minus; sin<super>2</super>x)e<super>cos x</super>; differentiating 2 ln(&pi;)&pi;<super>2x</super> multiplies by another 2 ln(&pi;) to yield 4(ln &pi;)<super>2</super>&pi;<super>2x</super>."),
        ("Line 26", "<code>f = @(x) log(g(x));</code> -- Defines the outer spectrum envelope f(x) = ln(g(x))."),
        ("Line 27", "<code>fp_exact = @(x) gp(x) / g(x);</code> -- Applies the logarithmic chain rule: d/dx [ln(g(x))] = g'(x) / g(x)."),
        ("Line 28", "<code>fpp_exact = @(x) (gpp(x)*g(x) - (gp(x))^2) / ((g(x))^2);</code> -- Applies the quotient rule to g'(x)/g(x): [g''(x)g(x) &minus; g'(x)<super>2</super>] / g(x)<super>2</super>."),
    ])

    story.append(Paragraph("Block 1.3 -- Part (a) Evaluation at x = 0.5 (Lines 30--53)", h2_style))
    add_code_block(story, "Problem1_Spectrum_Derivatives.m", p1, 30, 53, "Part (a) Analytical Evaluation")
    story.append(Paragraph(
        "<b>Block Explanation:</b> Lines 31--36 print the symbolic formulas (note MATLAB escapes a literal apostrophe/prime inside a string by doubling it: "
        "<code>f''(x)</code> prints <code>f'(x)</code>, and <code>f''''(x)</code> prints <code>f''(x)</code>!). Line 38 sets <code>x_eval = 0.5</code>; lines 39--44 evaluate "
        "<code>g(0.5) = 14.6747907248</code>, <code>gp(0.5) = 60.9783537617</code>, <code>gpp(0.5) = 116.5866277240</code>, yielding <code>fp_a = 4.1553133469</code> and "
        "<code>fpp_a = -9.3219414231</code>. Lines 46--52 print each value to 10 decimal places (<code>%.10f</code>).",
        body_style
    ))

    story.append(Paragraph("Block 1.4 -- Parts (b), (c) &amp; (d): O(h<super>2</super>) Finite-Difference Stencils &amp; Errors (Lines 54--100) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem1_Spectrum_Derivatives.m", p1, 54, 100, "O(h^2) Forward, Centered & Error Stencils")
    add_line_table(story, [
        ("Line 56", "<code>h = 0.05;</code> -- Sets the finite-difference frequency step h = 0.05 specified in the problem."),
        ("Lines 62--64", "Evaluates the envelope at three forward nodes: <code>f_x0 = f(0.50)</code>, <code>f_xh = f(0.55)</code>, and <code>f_x2h = f(0.60)</code>. Why 3 points? A 2-point forward difference [f(x+h)&minus;f(x)]/h is only O(h); achieving <b>O(h<super>2</super>)</b> forward accuracy requires combining 4f(x+h) and &minus;f(x+2h) to cancel the h<super>2</super>f''(x)/2 Taylor term."),
        ("Line 66", "<code>fp_fwd_05 = (-f_x2h + 4.0*f_xh - 3.0*f_x0) / (2.0*h);</code> -- Computes the 3-point O(h<super>2</super>) forward derivative at x = 0.5 (= 4.1255273373). Parentheses around <code>(2.0 * h)</code> are critical so MATLAB divides by 2h = 0.10 rather than dividing by 2 and multiplying by h!"),
        ("Line 80", "<code>f_xmh = f(x_eval - h);</code> -- Evaluates the backward neighbor f(0.45) needed for centered differencing."),
        ("Line 81", "<code>fp_cen_05 = (f_xh - f_xmh) / (2.0*h);</code> -- Computes the symmetric O(h<super>2</super>) centered difference [f(0.55) &minus; f(0.45)] / 0.10 (= 4.1749256779), reusing <code>f_xh</code> from line 63 to avoid redundant function evaluations."),
        ("Lines 90--93", "Computes absolute errors <code>err_fwd = |fp_a - fp_fwd_05|</code> (2.9786e-2) and <code>err_cen = |fp_a - fp_cen_05|</code> (1.9612e-2), plus percentage relative errors <code>(|err| / |fp_a|) * 100</code>."),
        ("Lines 95--99", "Prints a left-aligned summary table using fixed field widths (<code>%-28s</code> = 28-char left-aligned string, <code>%-18.10e</code> = scientific notation with 10 mantissa digits)."),
    ])

    story.append(Paragraph("Block 1.5 -- Real-Domain Frequency Grid Loop &amp; Plots (Lines 101--167) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem1_Spectrum_Derivatives.m", p1, 101, 167, "Passband Grid Loop & Subplots")
    add_line_table(story, [
        ("Lines 104--105", "<code>x_start = 0.20; N_grid = 17;</code> -- <b>Critical mathematical guard:</b> at x = 0, g(0) = 1 &minus; e = &minus;1.7183 &lt; 0, and g(x) crosses zero at x = 0.135824. Starting at x = 0.20 guarantees the leftmost stencil point x &minus; h = 0.15 &gt; 0.135824 so <code>log(g(...))</code> never produces complex numbers! With step 0.05, 17 points span 0.20 + 16(0.05) = 1.00."),
        ("Lines 106--111", "Preallocates six 17&times;1 column vectors with <code>zeros(N_grid, 1)</code> before the loop so MATLAB does not dynamically resize arrays on every iteration."),
        ("Lines 113--123", "Explicit <code>for i = 1:N_grid</code> loop: line 114 maps 1-based index <code>i</code> to frequency <code>xi = 0.20 + (i-1)*0.05</code>; lines 116--118 store exact f, f', f''; lines 121--122 compute the O(h<super>2</super>) forward and centered derivative approximations at every grid frequency."),
        ("Lines 130--134", "<code>for i = 1:2:N_grid</code> -- Loops with stride 2 (indices 1, 3, 5, ..., 17 corresponding to x = 0.20, 0.30, ..., 1.00) to print a compact verification table."),
        ("Lines 137--165", "Creates a 2-panel figure: <code>subplot(1,2,1)</code> overlays f(x), exact f'(x), forward O(h<super>2</super>), centered O(h<super>2</super>), and a yellow-filled star (<code>'kp'</code>) at x = 0.5; lines 155--160 compute pointwise errors via a loop and plot them on a logarithmic y-axis using <code>semilogy</code> in <code>subplot(1,2,2)</code>."),
    ])
    story.append(PageBreak())

    # =========================================================================
    # SCRIPT 2: Problem2_Surface_Shape_LSE.m
    # =========================================================================
    p2 = read_lines("Problem2_Surface_Shape_LSE.m")
    story.append(Paragraph("2. Walkthrough: Problem2_Surface_Shape_LSE.m (357 Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))

    story.append(Paragraph("Block 2.1 -- LSE Matrix Setup &amp; Augmented Matrix Assembly (Lines 1--37) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem2_Surface_Shape_LSE.m", p2, 16, 37, "System Definition & Augmented Matrix [A | b]")
    add_line_table(story, [
        ("Lines 17--22", "Defines the 3&times;3 photometric stereo direction matrix <code>A</code>, the 3&times;1 intensity column vector <code>b = [247; 248; 239]</code> (semicolons stack rows vertically), and system dimension <code>n = 3</code>."),
        ("Lines 30--36", "Builds the 3&times;4 augmented matrix <code>Aug = [A | b]</code> from scratch without MATLAB's concatenation shortcut: preallocates <code>zeros(3, 4)</code>, copies <code>A(i,j)</code> into columns 1..3 via the inner <code>j</code> loop, and places <code>b(i)</code> into column <code>n + 1 = 4</code> on line 35."),
    ])

    story.append(Paragraph("Block 2.2 -- Part (a): Gauss Elimination with Partial Pivoting (Lines 38--75) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem2_Surface_Shape_LSE.m", p2, 38, 75, "Forward Elimination with Partial Pivoting")
    add_line_table(story, [
        ("Line 39", "<code>for p = 1:(n - 1)</code> -- Outer pivot-stage loop over columns p = 1 and p = 2 (the last column p = n needs no elimination below it)."),
        ("Lines 40--47", "<b>Partial Pivoting Search:</b> Initializes <code>max_val = |Aug(p,p)|</code> and <code>pivot_row = p</code>, then scans candidate rows <code>r = (p+1):n</code> below the diagonal. Whenever <code>|Aug(r,p)| &gt; max_val</code>, updates <code>max_val</code> and records <code>pivot_row = r</code>. Selecting the largest pivot prevents division by zero and minimizes roundoff amplification!"),
        ("Lines 49--51", "Singularity check: if the largest available entry in column <code>p</code> has magnitude &lt; 10<super>-15</super>, all entries at/below the diagonal are zero to machine precision, so the matrix is singular and cannot be uniquely inverted."),
        ("Lines 54--60", "<b>Explicit Row Swap:</b> If a better pivot row was found (<code>pivot_row ~= p</code>), loops across columns <code>col = p:(n+1)</code> (columns 1..p-1 are already zero!) and swaps <code>Aug(p, col)</code> with <code>Aug(pivot_row, col)</code> using temporary scalar <code>tmp</code>."),
        ("Lines 63--68", "<b>Row Elimination Loop:</b> For every row <code>r = (p+1):n</code> below the pivot, line 64 computes multiplier <code>factor = Aug(r, p) / Aug(p, p)</code>. Lines 65--67 perform the row operation R<sub>r</sub> &larr; R<sub>r</sub> &minus; factor &middot; R<sub>p</sub> across columns <code>p</code> through <code>n+1</code> (including the RHS in column 4!), zeroing out <code>Aug(r, p)</code>."),
        ("Lines 71--75", "Prints the resulting upper-triangular augmented matrix <code>[U | c]</code>."),
    ])

    story.append(Paragraph("Block 2.3 -- Back Substitution &amp; Residual Check (Lines 77--104) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem2_Surface_Shape_LSE.m", p2, 77, 104, "Back Substitution & Infinity-Norm Residual")
    add_line_table(story, [
        ("Lines 78--79", "Preallocates <code>x_gauss = zeros(3, 1)</code> and loops <b>backward</b> <code>for i = n:-1:1</code> (i = 3, then 2, then 1) because row 3 contains only one unknown (x<sub>3</sub>)."),
        ("Lines 80--83", "Accumulates known upper-triangular terms <code>s = sum_{j=i+1}^n U(i,j)*x_gauss(j)</code>. <b>Subtle MATLAB detail:</b> when <code>i = 3</code>, the range <code>(i+1):n</code> is <code>4:3</code>, which is an empty range in MATLAB -- so the inner loop executes 0 times and <code>s</code> stays <code>0.0</code>!"),
        ("Line 84", "Solves for unknown i: <code>x_gauss(i) = (Aug(i, n+1) - s) / Aug(i, i)</code>, giving x<sub>3</sub> = &minus;254.5857, x<sub>2</sub> = 4.2328, x<sub>1</sub> = 0.1091."),
        ("Lines 88--98", "Computes infinity-norm residual ||Ax &minus; b||<sub>&infin;</sub> = max<sub>i</sub> |(Ax)<sub>i</sub> &minus; b<sub>i</sub>| via nested loops without built-in <code>norm()</code> or matrix multiplication, confirming machine-precision accuracy (&lt; 10<super>-13</super>)."),
    ])

    story.append(Paragraph("Block 2.4 -- Part (b): Cholesky Feasibility Checker (Lines 105--148) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem2_Surface_Shape_LSE.m", p2, 108, 148, "Symmetry & Sylvester Positive-Definiteness Checks")
    add_line_table(story, [
        ("Lines 111--123", "Tests symmetry A = A<super>T</super>: loops over strict upper-triangle pairs <code>i = 1:n</code>, <code>j = (i+1):n</code>, computing <code>|A(i,j) - A(j,i)|</code>. Since |&minus;0.9701 &minus; (&minus;0.2357)| = 0.7344 &gt; 10<super>-12</super>, sets <code>is_symmetric = false</code>."),
        ("Lines 126--131", "Computes Sylvester's leading principal minors from scratch: 1&times;1 minor &Delta;<sub>1</sub> = a<sub>11</sub> = 0.2425; 2&times;2 minor &Delta;<sub>2</sub> = a<sub>11</sub>a<sub>22</sub> &minus; a<sub>12</sub>a<sub>21</sub> = 0.058806; and 3&times;3 minor &Delta;<sub>3</sub> = det(A) = &minus;0.166339 via cofactor expansion along row 1."),
        ("Lines 133--147", "Combines all Cholesky requirements with short-circuit AND (<code>&&</code>). Because <code>is_symmetric == false</code>, <code>A(3,3) = -0.9428 &lt; 0</code>, and <code>det_A &lt; 0</code>, prints the two rigorous mathematical reasons why Cholesky (A = LL<super>T</super>) cannot be applied."),
    ])

    story.append(Paragraph("Block 2.5 -- Part (c): Doolittle LU Factorization &amp; Triangular Solves (Lines 149--214) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem2_Surface_Shape_LSE.m", p2, 152, 214, "Doolittle A = L*U, Forward & Backward Substitution")
    add_line_table(story, [
        ("Lines 154--158", "Initializes 3&times;3 matrices <code>L</code> and <code>U</code> to zeros, and sets unit diagonal <code>L(i,i) = 1.0</code> (the defining convention of <b>Doolittle's method</b>, as opposed to Crout's where U has 1s on the diagonal)."),
        ("Lines 160--168", "At stage <code>i</code>, computes row <code>i</code> of <code>U</code> across columns <code>k = i:n</code> using the matrix product identity A<sub>ik</sub> = &Sigma;<sub>j=1</sub><super>i-1</super> L<sub>ij</sub>U<sub>jk</sub> + L<sub>ii</sub>U<sub>ik</sub>. Since L<sub>ii</sub> = 1, solving for U<sub>ik</sub> gives <code>U(i,k) = A(i,k) - s</code>."),
        ("Lines 171--177", "Computes column <code>i</code> of <code>L</code> below the diagonal (rows <code>k = (i+1):n</code>) from A<sub>ki</sub> = &Sigma;<sub>j=1</sub><super>i-1</super> L<sub>kj</sub>U<sub>ji</sub> + L<sub>ki</sub>U<sub>ii</sub>, giving <code>L(k,i) = (A(k,i) - s) / U(i,i)</code>."),
        ("Lines 190--197", "<b>Forward Substitution (L*y = b):</b> Loops <b>top-to-bottom</b> <code>i = 1:n</code> because row 1 of L has only one unknown (y<sub>1</sub>), computing <code>y_lu(i) = (b(i) - s) / L(i,i)</code>."),
        ("Lines 200--207", "<b>Backward Substitution (U*x = y):</b> Loops <b>bottom-to-top</b> <code>i = n:-1:1</code> to solve for <code>x_lu</code>, matching <code>x_gauss</code> to all 10+ digits."),
    ])

    story.append(Paragraph("Block 2.6 -- Parts (d) &amp; (e): Jacobi vs. Gauss-Seidel Divergence (Lines 215--357) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem2_Surface_Shape_LSE.m", p2, 220, 327, "Diagonal Dominance, Spectral Radius, Jacobi & Gauss-Seidel")
    add_line_table(story, [
        ("Lines 221--234", "Checks strict row diagonal dominance |a<sub>ii</sub>| &gt; &Sigma;<sub>j&ne;i</sub> |a<sub>ij</sub>| via nested loops and <code>if j ~= i</code>. Rows 1 and 2 fail (0.2425 &lt; 0.9701)."),
        ("Lines 238--242 &amp; 289", "Computes exact spectral radii from the analytical eigenvalues of T<sub>J</sub> and T<sub>GS</sub>: with &alpha; = 0.9701/0.2425 = 4.000412 and &beta; = 0.2357/0.9428 = 0.25, <code>rho_J = sqrt(2*alpha*beta) = 1.414286 &gt; 1</code> and <code>rho_GS = 2*alpha*beta = 2.000206 &gt; 1</code>."),
        ("Lines 253--264", "<b>Jacobi Iteration Loop (CRITICAL ORAL POINT):</b> Inside iteration <code>k</code>, allocates a separate vector <code>x_new = zeros(n,1)</code>. Line 259 sums <code>A(i,j)*x_jac(j)</code> using ONLY the <b>previous iteration's vector</b> <code>x_jac</code>, stores into <code>x_new(i)</code>, and ONLY overwrites <code>x_jac = x_new</code> on line 264 <b>after</b> all three components finish!"),
        ("Lines 301--310", "<b>Gauss-Seidel Iteration Loop (CRITICAL CONTRAST):</b> There is <b>no</b> <code>x_new</code> buffer! Line 309 writes directly into <code>x_gs(i)</code> inside the <code>i</code> loop. Thus, when computing row <code>i = 3</code>, <code>j = 1</code> and <code>j = 2</code> automatically use the <b>brand-new</b> values x<sub>1</sub><super>(k+1)</super> and x<sub>2</sub><super>(k+1)</super> computed moments earlier in the same iteration!"),
        ("Lines 267--273 &amp; 312--318", "Computes infinity-norm error <code>||x^(k) - x*||_inf</code> against the exact solution <code>x_gauss</code> at each iteration so we can plot exponential divergence in lines 330--356."),
    ])
    add_box(story,
        "<b>Top Oral Defense Question for Problem 2:</b> <i>\"If I delete <code>x_new</code> in Jacobi (line 254) and write directly to <code>x_jac(i)</code> on line 262, what happens?\"</i><br/>"
        "<b>Answer:</b> Your Jacobi code silently turns into <b>Gauss-Seidel</b>! Jacobi is a simultaneous update (all unknowns use step k values), whereas Gauss-Seidel is a sequential in-place update (unknown i immediately uses step k+1 values for j &lt; i).",
        bg=c_warnbg, bd=c_warnbd
    )
    story.append(PageBreak())

    # =========================================================================
    # SCRIPT 3: Problem3_Rectifier_Capacitor_ODE.m
    # =========================================================================
    p3 = read_lines("Problem3_Rectifier_Capacitor_ODE.m")
    story.append(Paragraph("3. Walkthrough: Problem3_Rectifier_Capacitor_ODE.m (184 Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))

    story.append(Paragraph("Block 3.1 -- Parameters &amp; Part (a) Explicit Euler Loop (Lines 16--46) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem3_Rectifier_Capacitor_ODE.m", p3, 16, 46, "Circuit Setup & Explicit Euler Method")
    add_line_table(story, [
        ("Lines 17--22", "Sets <code>C = 150.0e-6</code> F, <code>t0 = 0</code>, <code>v0 = 0</code>, <code>t_end = 0.00004</code> s, and <code>h = 0.00002</code> s. Line 22 uses <code>round((t_end - t0)/h)</code> (= 2) instead of <code>floor</code> so binary floating-point representation like <code>1.9999999999999998</code> never accidentally drops the last step!"),
        ("Lines 29--32", "Preallocates 3&times;1 state vectors <code>t_eul</code> and <code>v_eul</code> (<code>N_step + 1 = 3</code> entries because MATLAB is 1-indexed: index 1 holds t<sub>0</sub>=0, index 2 holds t<sub>1</sub>=20 &mu;s, index 3 holds t<sub>2</sub>=40 &mu;s)."),
        ("Lines 34--40", "Explicit Euler loop: extracts current state <code>(ti, vi)</code>, calls local function <code>k1 = rectifier_rhs(ti, vi, C)</code> to get slope dv/dt, advances voltage linearly via <code>v_eul(i+1) = vi + h*k1</code>, and advances time <code>t_eul(i+1) = ti + h</code>."),
    ])

    story.append(Paragraph("Block 3.2 -- Part (b): All Three RK2 Methods (Heun, Midpoint, Ralston) (Lines 47--109) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem3_Rectifier_Capacitor_ODE.m", p3, 50, 109, "RK2 Heun, Midpoint & Ralston Loops")
    add_line_table(story, [
        ("Lines 57--63 (Heun)", "<b>RK2 Heun (a<sub>1</sub>=1/2, a<sub>2</sub>=1/2, p<sub>1</sub>=1, q<sub>11</sub>=1):</b> Line 60 computes initial slope <code>k1</code> at <code>(ti, vi)</code>. Line 61 predicts voltage at the <b>full end of the step</b> <code>vi + k1*h</code> at time <code>ti + h</code> to evaluate end-slope <code>k2</code>. Line 62 averages both slopes equally: <code>vi + (0.5*k1 + 0.5*k2)*h</code>."),
        ("Lines 77--83 (Midpoint)", "<b>RK2 Midpoint (a<sub>1</sub>=0, a<sub>2</sub>=1, p<sub>1</sub>=1/2, q<sub>11</sub>=1/2):</b> Line 80 gets <code>k1</code>; line 81 steps halfway across the interval to <code>(ti + 0.5*h, vi + 0.5*k1*h)</code> to evaluate midpoint slope <code>k2</code>; line 82 uses <b>100% weight on k2</b> (<code>vi + k2*h</code>)."),
        ("Lines 97--103 (Ralston)", "<b>RK2 Ralston (a<sub>1</sub>=1/3, a<sub>2</sub>=2/3, p<sub>1</sub>=3/4, q<sub>11</sub>=3/4):</b> Line 101 evaluates <code>k2</code> at three-quarters of the step <code>(ti + 0.75*h, vi + 0.75*k1*h)</code>, and line 102 combines slopes with weights 1/3 and 2/3 (<code>(1/3)*k1 + (2/3)*k2</code>), minimizing the RK2 Taylor truncation error bound."),
    ])

    story.append(Paragraph("Block 3.3 -- Fine Reference RK4 &amp; First-Principles Rectifier RHS Function (Lines 110--184) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem3_Rectifier_Capacitor_ODE.m", p3, 110, 184, "Reference Trajectory & Local Function rectifier_rhs")
    add_line_table(story, [
        ("Lines 111--125", "Integrates the exact same ODE with <code>N_ref = 4000</code> steps (step size <code>h_ref = 10 ns &lt;&lt; tau = 6 us</code>) using classical RK4 to obtain the true reference voltage <code>v_true = 15.97411840 V</code> for error comparison."),
        ("Line 166", "<code>function dv = rectifier_rhs(t, v, C)</code> -- Local helper function placed at the bottom of the script (valid in MATLAB R2016b+)."),
        ("Lines 168--173", "Evaluates AC source <code>18.0 * cos(120.0 * pi * t)</code> (60 Hz full-wave rectified = 120&pi; rad/s) and computes its absolute value <code>|18 cos(120&pi;t)|</code> explicitly using an <code>if ac_term &lt; 0.0</code> branch rather than built-in <code>abs()</code>."),
        ("Lines 176--181", "Computes forward diode current <code>(abs_ac - 2.0 - v) / 0.04</code> (2 V bridge diode drop, 0.04 &Omega; source resistance) and implements <code>max(..., 0)</code> via an explicit <code>if diode_current &gt; 0.0</code> branch: when capacitor voltage <code>v</code> exceeds <code>abs_ac - 2</code>, diodes block reverse current so <code>rect_current = 0.0</code>."),
        ("Line 183", "<code>dv = (1.0 / C) * (-0.1 + rect_current);</code> -- Kirchhoff's Current Law on the capacitor: C(dv/dt) = i<sub>rectifier</sub> &minus; i<sub>load</sub>, where constant load draw is 0.1 A."),
    ])
    story.append(PageBreak())

    # =========================================================================
    # SCRIPT 4: Problem4_Singular_IVP_RK4.m
    # =========================================================================
    p4 = read_lines("Problem4_Singular_IVP_RK4.m")
    story.append(Paragraph("4. Walkthrough: Problem4_Singular_IVP_RK4.m (107 Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))

    story.append(Paragraph("Block 4.1 -- Classical 4th-Order Runge-Kutta Loop &amp; Singular RHS (Lines 17--107) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem4_Singular_IVP_RK4.m", p4, 17, 107, "Complete RK4 Solver & Removable Singularity Handler")
    add_line_table(story, [
        ("Lines 18--22", "<code>h = 2.0^(-7);</code> -- Step size 1/128 = 0.0078125. Because 2<super>-7</super> is an exact power of 2, its IEEE-754 binary mantissa has <b>zero rounding error</b>, so 128 additions of <code>h</code> land on <code>t = 1.0000000000000000</code> exactly!"),
        ("Lines 24--31", "Preallocates 129&times;1 vectors for time <code>t_vec</code>, RK4 state <code>x_rk4</code>, analytical solution <code>x_exact</code>, and pointwise error <code>abs_error</code>, initializing index 1 to (t<sub>0</sub>, x<sub>0</sub>) = (0, 0)."),
        ("Lines 38--41", "<b>Four Classical RK4 Stages:</b><br/>&bull; <code>k1 = ivp_rhs(ti, xi)</code> -- slope at start of step.<br/>&bull; <code>k2 = ivp_rhs(ti + 0.5*h, xi + 0.5*h*k1)</code> -- first midpoint trial slope using Euler half-step with k<sub>1</sub>.<br/>&bull; <code>k3 = ivp_rhs(ti + 0.5*h, xi + 0.5*h*k2)</code> -- corrected midpoint slope using Euler half-step with k<sub>2</sub>.<br/>&bull; <code>k4 = ivp_rhs(ti + h, xi + h*k3)</code> -- full-step endpoint slope predicted using k<sub>3</sub>."),
        ("Lines 44--47", "Advances state with Simpson's 1/3-style RK4 weights <code>(h/6)*(k1 + 2*k2 + 2*k3 + k4)</code>, updates <code>t_vec(i+1)</code>, evaluates exact solution <code>t * asin(t)</code>, and records <code>|x_exact - x_rk4|</code>."),
        ("Lines 54--59", "Loops over selected step indices <code>checkpoints = [0, 1, 2, ..., 128]</code>, indexing MATLAB arrays at <code>s + 1</code> to print the convergence &amp; boundary-error table."),
        ("Line 89", "<code>semilogy(t_vec(2:end), abs_error(2:end), ...)</code> -- Slices from index <code>2:end</code> to skip t<sub>0</sub> = 0 where error is identically 0 (since log<sub>10</sub>(0) = &minus;&infin; cannot be plotted on a log axis)."),
        ("Lines 100--107", "<b>Local Function <code>ivp_rhs(t, x)</code>:</b> Line 101 explicitly implements the problem's boundary definition <code>if (t == 0.0) &amp;&amp; (x == 0.0), val = 0.0</code> so Step 1's <code>k1</code> does not divide <code>0/0 = NaN</code>! For all other points, computes <code>ratio = x/t</code> and <code>ratio + t*(1/cos(ratio))</code> = x/t + t sec(x/t)."),
    ])
    add_box(story,
        "<b>Top Oral Defense Question for Problem 4:</b> <i>\"RK4 is O(h<super>4</super>), where (2<super>-7</super>)<super>4</super> &approx; 3.7 &times; 10<super>-9</super>. Why is the error at t = 1 equal to 0.0517 instead of 10<super>-9</super>?\"</i><br/>"
        "<b>Answer:</b> Order O(h<super>4</super>) requires f(t,x) and its first four derivatives to be bounded and Lipschitz continuous on [0, 1]. Here two singularities violate that assumption: "
        "(1) at (0,0), f(t, mt) &rarr; m depends on ray slope m, creating a Step-1 error of h<super>2</super>/6 = 1.02&times;10<super>-5</super>; and (2) as t &rarr; 1<super>&minus;</super>, x(t)/t = arcsin(t) &rarr; &pi;/2 so sec(x/t) &rarr; +&infin;!",
        bg=c_warnbg, bd=c_warnbd
    )
    story.append(PageBreak())

    # =========================================================================
    # SCRIPT 5: Problem5_Network_Delay_Optimization.m
    # =========================================================================
    p5 = read_lines("Problem5_Network_Delay_Optimization.m")
    story.append(Paragraph("5. Walkthrough: Problem5_Network_Delay_Optimization.m (179 Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))

    story.append(Paragraph("Block 5.1 -- M/M/1 Delay, Gradient &amp; Hessian Handles + Sylvester Grid Check (Lines 17--74) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem5_Network_Delay_Optimization.m", p5, 17, 65, "Network Handles & Positive-Definiteness Grid Loop")
    add_line_table(story, [
        ("Lines 18--21", "Sets link capacities <code>c1 = 7.0</code> Mbps, <code>c2 = 3.0</code> Mbps, Link-2 extra penalty <code>Dp = 0.1</code>, and total traffic demand <code>H = 5.0</code> Mbps."),
        ("Lines 24--34", "Defines anonymous functions for network delay <code>F_delay(x1,x2)</code>, first partials <code>dF_dx1 = c1/[H*(c1-x1)^2]</code> and <code>dF_dx2 = c2/[H*(c2-x2)^2] + Dp/H</code>, and 2&times;2 Hessian entries <code>H11_fn = 2*c1/[H*(c1-x1)^3]</code>, <code>H12_fn = 0</code>, <code>H21_fn = 0</code>, <code>H22_fn = 2*c2/[H*(c2-x2)^3]</code>."),
        ("Lines 53--64", "Numerically verifies positive definiteness across the feasible M/M/1 region (0 &le; x<sub>1,1</sub> &lt; 7, 0 &le; x<sub>1,2</sub> &lt; 3) using nested <code>for</code> loops: evaluates Sylvester's leading principal minors <code>minor_1 = h11</code> and <code>minor_2 = h11*h22 - 0</code>, checking <code>if (minor_1 &lt;= 0) || (minor_2 &lt;= 0)</code>. All points pass (<code>all_pd = true</code>), confirming strict convexity."),
    ])

    story.append(Paragraph("Block 5.2 -- Part (b): KKT Lagrange-Newton Optimization Loop (Lines 76--139) [LINE-BY-LINE]", h2_style))
    add_code_block(story, "Problem5_Network_Delay_Optimization.m", p5, 82, 139, "Equality-Constrained KKT Newton while Loop")
    add_line_table(story, [
        ("Lines 82--86", "Sets convergence tolerance <code>tol = 1e-12</code>, safety cap <code>max_iter = 30</code>, and feasible midpoint initial guess <code>x1_k = 3.5</code> Mbps, <code>x2_k = 5.0 - 3.5 = 1.5</code> Mbps (since x<sub>1,2</sub> &lt; 3 requires x<sub>1,1</sub> = 5 &minus; x<sub>1,2</sub> &gt; 2, so the valid interval is (2, 5])."),
        ("Lines 98--104", "Starts <code>while k &lt; max_iter</code> and evaluates current delay <code>F_val</code>, gradient components <code>g1, g2</code>, and positive diagonal Hessian entries <code>h11, h22</code>."),
        ("Lines 111--115", "<b>Exact 3&times;3 KKT System Elimination (Most Important Math Block!):</b><br/>We solve the equality-constrained Newton system:<br/>"
                            "&nbsp;&nbsp;(1) h<sub>11</sub> &Delta;x<sub>1</sub> + &lambda; = &minus;g<sub>1</sub>, &nbsp;&nbsp; (2) h<sub>22</sub> &Delta;x<sub>2</sub> + &lambda; = &minus;g<sub>2</sub>, &nbsp;&nbsp; (3) &Delta;x<sub>1</sub> + &Delta;x<sub>2</sub> = r<sub>c</sub>, where <code>rhs_c = H - (x1_k + x2_k)</code>.<br/>"
                            "Subtracting (2) from (1) eliminates &lambda;: h<sub>11</sub>&Delta;x<sub>1</sub> &minus; h<sub>22</sub>&Delta;x<sub>2</sub> = &minus;(g<sub>1</sub> &minus; g<sub>2</sub>) = <code>-red_g</code>.<br/>"
                            "Substituting &Delta;x<sub>2</sub> = r<sub>c</sub> &minus; &Delta;x<sub>1</sub> gives (h<sub>11</sub> + h<sub>22</sub>)&Delta;x<sub>1</sub> = &minus;red_g + h<sub>22</sub>r<sub>c</sub> &rarr; Line 113: <code>dx1 = (-red_g + h22*rhs_c) / (h11 + h22)</code>!<br/>"
                            "Line 114 recovers <code>dx2 = rhs_c - dx1</code>, and Line 115 recovers Lagrange multiplier <code>lam_k = -g1 - h11*dx1</code>. Zero matrix backslash needed!"),
        ("Lines 117--127", "Logs iteration <code>k</code> into history arrays (at MATLAB index <code>k + 1</code>), prints the iteration row, and breaks as soon as BOTH step size <code>|dx1| &lt; 1e-12</code> AND KKT gradient residual <code>|g1 - g2| &lt; 1e-12</code>."),
        ("Lines 129--138", "Updates <code>x1_k = x1_k + dx1</code>, <code>x2_k = x2_k + dx2</code>, increments <code>k</code>, and after convergence trims the preallocated history vectors to the actual <code>n_used = k + 1 = 6</code> entries (iterations 0..5)."),
    ])

    story.append(Paragraph("Block 5.3 -- Summary Reporting &amp; Convexity Visualization (Lines 140--179)", h2_style))
    add_code_block(story, "Problem5_Network_Delay_Optimization.m", p5, 140, 179, "Optimal Metrics & Convergence Plots")
    story.append(Paragraph(
        "<b>Block Explanation:</b> Lines 140--149 print the converged allocation (<code>x_11* = 4.0576564512 Mbps</code>, <code>x_12* = 0.9423435488 Mbps</code>, "
        "<code>F* = 0.3862519322</code>, link utilizations 57.97% and 31.41%, and positive optimal Hessian entries confirming a strict global minimum). "
        "Lines 155--162 generate 250 evenly spaced points across [2.15, 4.95] via an explicit <code>for</code> loop (avoiding built-in <code>linspace</code>) to plot the U-shaped convex delay curve, "
        "and line 173 adds a tiny <code>1e-18</code> floor to <code>hist_grad</code> before calling <code>semilogy</code> so machine-zero residuals never trigger log(0) warnings.",
        body_style
    ))

    # =========================================================================
    # SCRIPT 6: run_all.m
    # =========================================================================
    story.append(Spacer(1, 6))
    r_all = read_lines("run_all.m")
    story.append(Paragraph("6. Walkthrough: run_all.m (29 Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))
    add_code_block(story, "run_all.m", r_all, 1, 29, "Master Sequential Execution Script")
    story.append(Paragraph(
        "<b>Block Explanation:</b> Executes all five problem scripts sequentially using MATLAB's <code>run('ScriptName.m')</code> command. "
        "Each individual script clears the workspace at startup so variable names (such as <code>h</code> or <code>i</code>) never collide across problems.",
        body_style
    ))

    # =========================================================================
    # SCRIPT 7: Problem6_MNIST_MLP_Regression.py
    # =========================================================================
    story.append(PageBreak())
    p6 = read_lines("Problem6_MNIST_MLP_Regression.py")
    story.append(Paragraph(f"7. Walkthrough: Problem6_MNIST_MLP_Regression.py ({len(p6)} Lines)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_navy, spaceBefore=1, spaceAfter=4))

    story.append(Paragraph(
        "<b>Script Overview:</b> Coded in Python using classical NumPy for every forward, backward, and optimizer step (plus PyTorch only in Block 4 for an independent autograd parity check). "
        "Lines 1--57 import standard numerical/plotting libraries, detect optional PyTorch, and resolve repository paths via <code>resolve_paths()</code>.",
        body_style
    ))

    story.append(Paragraph("Block 7.1 -- Data Loading, Integrity Checks &amp; Split-Before-Scaling (Lines 58--107)", h2_style))
    add_code_block(story, "Problem6_MNIST_MLP_Regression.py", p6, 58, 107, "MNIST Ingestion & Leak-Free Splits")
    add_line_table(story, [
        ("59-69", "Checks for cached <code>mnist_784.npz</code>; on cache miss, downloads OpenML <code>mnist_784</code> with <code>parser=\"liac-arff\"</code> (avoids needing pandas) and compresses to uint8/int64 NPZ."),
        ("72-74", "Verifies data sanity before preprocessing: exact shape <code>(70000, 784)</code>, zero NaNs in <code>X_raw</code>/<code>y_raw</code>, and pixel bounds inside <code>[0, 255]</code>."),
        ("77-87", "Splits <b>before scaling</b>: first 60,000 dev vs. last 10,000 held-out test; stratified 50,000 train + 10,000 validation split; and stratified 5,000 subset for Exp 1."),
        ("91-107", "Loops over each split to scale pixels independently into <code>float32</code> in <code>[0, 1]</code> (<code>/ 255.0</code>) so zero statistics leak, and constructs Formulation A 10-D one-hot vectors (<code>Y_*_oh</code>), Formulation B 1-D scalar labels (<code>Y_*_sc</code>), and per-class counts."),
    ])

    story.append(Paragraph("Block 7.2 -- NumPyMLP: Forward Pass, MSE Backprop &amp; Optimizer Step (Lines 151--202)", h2_style))
    add_code_block(story, "Problem6_MNIST_MLP_Regression.py", p6, 151, 202, "NumPyMLP Activation, Forward, Backward, Step & Evaluation")
    add_line_table(story, [
        ("113-116", "<code>predict_digits()</code> decodes network outputs using <code>argmax</code> for Formulation A (10-D one-hot) or rounded/clipped integer <code>[0, 9]</code> for Formulation B (1-D scalar)."),
        ("126-149", "(Above snippet) <code>__init__</code> initializes weights using He variance <code>sqrt(2/n_in)</code> for ReLU or Xavier/LeCun <code>sqrt(1/n_in)</code> otherwise, plus zero biases and zero momentum buffers <code>vW</code>, <code>vb</code>."),
        ("151-168", "<code>_activate()</code> and <code>forward(X, store_cache=True)</code> apply <code>max(0, Z)</code> or <code>tanh(Z)</code> on hidden layers, keep the output layer <b>linear</b> (regression formulation), and cache <code>cache_H</code>/<code>cache_Z</code> when training."),
        ("170-173", "<code>backward(Y)</code> initializes output error <code>&delta;(L) = (2 / (B * k)) * (Y_hat - Y)</code>, the exact derivative of MSE <code>(1 / (B * k)) * ||Y_hat - Y||<sub>F</sub><super>2</super></code>."),
        ("175-180", "Loops backward over layers <code>L-1 .. 0</code>: computes parameter gradients <code>dW[l] = H_prev<super>T</super> &delta;(l)</code>, summed bias gradient <code>db[l] = &Sigma;<sub>batch</sub> &delta;(l)</code>, and backpropagates through ReLU indicator <code>(Z &gt; 0)</code> or Tanh derivative <code>(1 - H<super>2</super>)</code>."),
        ("182-191", "<code>step()</code> adds L2 weight-decay gradient <code>&lambda; W[l]</code> only to weights (not biases), updates velocity buffers <code>v = &beta; v + g</code> when momentum &gt; 0, and subtracts <code>lr * update</code>."),
        ("193-202", "Computes exact Frobenius norm <code>sqrt(&Sigma; ||W||<sub>F</sub><super>2</super>)</code>, runs chunked inference via <code>forward(..., store_cache=False)</code>, and returns MSE, accuracy, predictions, and raw outputs."),
    ])

    story.append(Paragraph("Block 7.3 -- Training Loop, Cosine LR Schedule &amp; Divergence Guard (Lines 205--261)", h2_style))
    add_code_block(story, "Problem6_MNIST_MLP_Regression.py", p6, 205, 261, "train_numpy_mlp Unified Mini-Batch & Full-Batch Loop")
    add_line_table(story, [
        ("216", "Implements smooth Cosine Annealing LR schedule down to <code>0.005</code> when <code>cosine_lr=True</code> (used in Bonus Exp 5 alongside momentum &beta;=0.9)."),
        ("218-222", "Builds the epoch batch list cleanly: single full-dataset slice <code>[slice(None)]</code> for Full-Batch GD (<code>batch_size &ge; N</code>), or seeded PCG64 shuffled slices (<code>rng.permutation(N)</code>) of size <code>B</code> for Mini-Batch SGD."),
        ("224-236", "Unified training loop executes forward, running MSE/accuracy accumulation, <code>backward(Y_b)</code>, and <code>step()</code> per batch without repeating code across full-batch and mini-batch regimes."),
        ("228 &amp; 238-249", "Early divergence guard checks <code>np.isfinite(Y_hat_b).all()</code> and overflow cap <code>MSE &gt; 1e6</code> under <code>np.errstate</code>; cleanly aborts diverged <code>lr = 2.0</code> runs as <code>NaN</code> without stalling CPU."),
        ("241-252", "Evaluates held-out validation set (10,000 samples) once per completed epoch, logs history curves, and records exact final training metrics."),
    ])

    story.append(Paragraph("Block 7.4 -- Closed-Form Ridge &amp; PyTorch Autograd Parity Benchmark (Lines 267--350)", h2_style))
    add_code_block(story, "Problem6_MNIST_MLP_Regression.py", p6, 267, 332, "Ridge Normal Equations & PyTorch Parity")
    add_line_table(story, [
        ("267-276", "<b>Exact Convex Solver:</b> Augments <code>X</code> with a column of ones in float64, builds normal matrix <code>A = X<sub>aug</sub><super>T</super>X<sub>aug</sub> + diag((N k &lambda;/2) reg_diag)</code> leaving bias unpenalized, and solves <code>A W<sub>aug</sub> = X<sub>aug</sub><super>T</super> Y</code>."),
        ("273-275", "Mathematically aligns the penalty scale <code>(N k &lambda; / 2)</code> so closed-form Ridge minimizes the <b>exact same</b> regularized MSE objective as <code>NumPyMLP</code>."),
        ("291-304", "<b>Zero-Tolerance Parity Test:</b> Copies the exact initial weights and biases from <code>NumPyMLP</code> (transposed because <code>nn.Linear</code> stores <code>[out, in]</code>) into <code>nn.Sequential</code>."),
        ("306-326", "Configures PyTorch <code>optim.SGD</code> with weight decay on weights only (<code>weight_decay=0.0</code> on bias) and steps through the exact same seeded permutation order for 12 epochs, achieving 95.98% (NumPy) vs. 95.97% (PyTorch)."),
        ("338-350", "<code>compute_confusion_and_f1()</code> populates the 10x10 confusion matrix with pure loops/indexing and derives per-digit Precision, Recall, F1, and Support."),
    ])

    story.append(Paragraph("Block 7.5 -- Diagnostic Figures, Experiments 1--5 &amp; Held-Out Test Driver (Lines 356--644)", h2_style))
    story.append(Paragraph(
        "<b>Block Explanation:</b> Lines 356--482 generate three 300-DPI multi-panel figures using Matplotlib via compact local helpers <code>style_ax()</code>, <code>label_bars()</code>, and <code>save_fig()</code>. "
        "Lines 488--644 implement <code>main()</code> with a concise <code>run()</code> wrapper and configuration tables executing Experiments 1--5 strictly on training and validation splits, printing summary tables, "
        "<b>evaluating the untouched 10,000 held-out test set ONCE at lines 605--632</b> (reaching <b>97.76%</b> accuracy and 0.00513 test MSE with NumPy Momentum+Cosine), and writing <code>problem6_results.json</code>.",
        body_style
    ))
    add_box(story, (
        "<b>In-Person Oral Evaluation Key Questions &amp; Answers (Problem 6):</b><br/>"
        "<b>1. Why split before dividing by 255?</b> Dividing by constant 255 preserves feature independence, whereas any split-dependent scaler (like min-max or z-score fit on full data) leaks validation/test distribution statistics into training.<br/>"
        "<b>2. Why does One-Hot MSE (95.61%) beat Scalar MSE (58.85%)?</b> Scalar regression maps unrelated classes onto an arbitrary ordinal line (penalizing predicting 0 for 9 more than predicting 8, and averaging ambiguous digits toward 4.5); one-hot treats all 10 classes symmetrically in Euclidean space.<br/>"
        "<b>3. Why did lr = 2.0 diverge and how does L2 decay affect W?</b> At lr = 2.0, step size exceeds 2/&lambda;<sub>max</sub>(H), causing exponential weight explosion; moderate L2 decay (&lambda; = 10<super>-4</super>) shrinks ||W||<sub>F</sub> from 19.98 to 16.16 and improves generalization (96.38%)."
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Line-by-Line Code Explanation PDF built successfully: {out_pdf}")


if __name__ == "__main__":
    build_pdf()
