"""
MATH502 Assignment 2 Comprehensive Solutions & MATLAB Code Guide PDF Generator
German University in Cairo (GUC) - Faculty of IET
Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
Instructor: Dr. Mohammad Shehab | TA: Eng. Bahaaeldin Ibrahim
"""

import os
import json
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether, HRFlowable, Preformatted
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
            self.setFont("Arial", 7.5)
            self.setFillColor(colors.HexColor('#475569'))
            self.drawString(48, 755, "MATH502: Numerical Methods  |  Assignment 2 Comprehensive Solutions & Code Guide")
            self.drawRightString(564, 755, "GUC -- Faculty of IET")
            self.setStrokeColor(colors.HexColor('#cbd5e1'))
            self.setLineWidth(0.6)
            self.line(48, 748, 564, 748)

            self.line(48, 42, 564, 42)
            self.drawString(48, 30, "Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)  |  Dr. Mohammad Shehab")
            self.drawRightString(564, 30, f"Page {self._pageNumber} of {page_count}")
            self.restoreState()


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
SUB_DIR = ROOT_DIR / "MATH502_Assignment2_Submission"
FIG_DIR = BASE_DIR / "figures"


def load_script(name):
    path = SUB_DIR / name
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def build_pdf():
    pdf_filename = str(BASE_DIR / "MATH502_Assignment2_Solutions_and_Code_Guide.pdf")

    with open(BASE_DIR / "problem6_results.json", "r", encoding="utf-8") as fh:
        p6 = json.load(fh)

    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=44,
        bottomMargin=44,
        title="MATH502 Assignment 2 Comprehensive Solutions & Code Guide",
        author="Mazen Altelbany & Yahia Talaat",
        subject="MATH502 Assignment 2 Solutions, Oral Evaluation Guide & Source Code",
        creator="MATLAB R2026a / Python / ReportLab"
    )

    styles = getSampleStyleSheet()
    c_primary     = colors.HexColor('#1e3a8a')
    c_secondary   = colors.HexColor('#0d9488')
    c_dark        = colors.HexColor('#0f172a')
    c_slate       = colors.HexColor('#475569')
    c_code_bg     = colors.HexColor('#f8fafc')
    c_code_border = colors.HexColor('#cbd5e1')
    c_callout_bg  = colors.HexColor('#eff6ff')

    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontName='Arial-Bold', fontSize=18, leading=22, textColor=c_primary, alignment=1, spaceAfter=5)
    subtitle_style = ParagraphStyle('DocSubtitle', parent=styles['Normal'], fontName='Arial', fontSize=10, leading=13.5, textColor=c_slate, alignment=1, spaceAfter=10)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontName='Arial-Bold', fontSize=12, leading=15, textColor=c_primary, spaceBefore=8, spaceAfter=4, keepWithNext=True)
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'], fontName='Arial-Bold', fontSize=9.5, leading=12.5, textColor=c_secondary, spaceBefore=6, spaceAfter=3, keepWithNext=True)
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontName='Arial', fontSize=8.5, leading=11.5, textColor=c_dark, spaceAfter=4)
    code_font_style = ParagraphStyle('CodeFont', fontName='Courier', fontSize=6.4, leading=8.1, textColor=c_dark)
    code_header_style = ParagraphStyle('CodeHeader', fontName='Arial-Bold', fontSize=7.5, leading=9.5, textColor=c_primary)
    caption_style = ParagraphStyle('Caption', parent=styles['Italic'], fontName='Arial-Italic', fontSize=7.5, leading=9.5, textColor=c_slate, alignment=1, spaceBefore=3, spaceAfter=5)
    callout_style = ParagraphStyle('Callout', parent=styles['Normal'], fontName='Arial', fontSize=8.1, leading=11.2, textColor=c_primary)

    def make_code_flowables(title, code_str, chunk_size=38):
        lines = code_str.strip().split('\n')
        flowables = []
        total_chunks = (len(lines) + chunk_size - 1) // chunk_size
        for idx in range(total_chunks):
            start = idx * chunk_size
            end = min(start + chunk_size, len(lines))
            chunk_text = '\n'.join(lines[start:end])
            sub_title = f"<b>Script:</b> <code>{escape(title)}</code> &nbsp;&nbsp;|&nbsp;&nbsp; <b>Part {idx+1} of {total_chunks}</b> (Lines {start+1}-{end})"
            hdr_para = Paragraph(sub_title, code_header_style)
            pre_f = Preformatted(chunk_text, code_font_style)
            t = Table([[hdr_para], [pre_f]], colWidths=[516])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e2e8f0')),
                ('BACKGROUND', (0, 1), (-1, -1), c_code_bg),
                ('BOX', (0, 0), (-1, -1), 0.75, c_code_border),
                ('LINEBELOW', (0, 0), (-1, 0), 0.75, c_code_border),
                ('TOPPADDING', (0, 0), (-1, -1), 2.5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            flowables.append(t)
        return flowables

    def make_callout(html_text, bg=c_callout_bg, border=c_primary):
        t = Table([[Paragraph(html_text, callout_style)]], colWidths=[516])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), bg),
            ('BOX', (0, 0), (-1, -1), 0.85, border),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        return t

    story = []

    # Cover Page
    story.append(Spacer(1, 30))
    story.append(Paragraph("GERMAN UNIVERSITY IN CAIRO (GUC)", subtitle_style))
    story.append(Paragraph("MATH502: Numerical Methods -- Assignment 2", title_style))
    story.append(Paragraph("Comprehensive Solutions, In-Person Oral Evaluation Prep &amp; First-Principles Code Guide", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=c_primary, spaceBefore=6, spaceAfter=14))

    story.append(make_callout(
        "<b>Students:</b> Mazen Altelbany (ID: 64-12371, Tutorial: T-04) &amp; Yahia Talaat (ID: 64-3581, Tutorial: T-02)<br/>"
        "<b>Instructor:</b> Dr. Mohammad Shehab &nbsp;&nbsp;|&nbsp;&nbsp; <b>TA:</b> Eng. Bahaaeldin Ibrahim (bahaaeldin.ibrahim@guc.edu.eg)<br/>"
        "<b>Deadline:</b> December 15, 2026 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Languages:</b> MATLAB R2026a (Problems 1--5) &amp; Python 3.11 / NumPy / PyTorch (Problem 6)"
    ))
    story.append(Spacer(1, 14))

    story.append(Paragraph("<b>Purpose of This Comprehensive Guide:</b>", h2_style))
    story.append(Paragraph(
        "Because Assignment 2 includes an <b>in-person individual evaluation for each group member</b>, this companion guide documents: "
        "(1) every mathematical step and theoretical theorem behind Problems 1--6, (2) why specific numerical methods succeed, diverge, or lose order of accuracy, "
        "(3) complete MATLAB and Python source listings coded strictly from first principles, and (4) expected oral-defense questions and crisp engineering answers.",
        body_style
    ))
    story.append(PageBreak())

    problems = [
        (
            "1. Problem 1: Smoothly Windowed Spectrum Envelope Derivatives",
            "Problem1_Spectrum_Derivatives.m",
            "figures/fig_a2_problem1.png",
            "<b>Analytical Results:</b> f'(0.5) = <b>4.1553133469</b>, f''(0.5) = <b>&minus;9.3219414231</b>.<br/>"
            "<b>Numerical Results (h = 0.05):</b> Forward O(h<super>2</super>) f'(0.5) = <b>4.1255273373</b> (|Error| = 2.9786e-02); "
            "Centered O(h<super>2</super>) f'(0.5) = <b>4.1749256779</b> (|Error| = 1.9612e-02).<br/>"
            "<b>Oral Evaluation Key Point:</b> Both stencils are O(h<super>2</super>), yet centered difference is ~1.52x more accurate because its Taylor leading error "
            "term is &minus;(h<super>2</super>/6)f'''(&xi;) versus +(h<super>2</super>/3)f'''(&xi;) for 3-point forward difference. Also note g(0) = 1 &minus; e = &minus;1.7183 &lt; 0, so f(x) = ln(g(x)) is real for x &gt; 0.135824."
        ),
        (
            "2. Problem 2: Photometric Stereo Surface Shape LSE",
            "Problem2_Surface_Shape_LSE.m",
            "figures/fig_a2_problem2.png",
            "<b>Direct Methods (Gauss &amp; Doolittle LU) SUCCEED:</b> x<sub>1</sub> = <b>0.1090524582</b>, x<sub>2</sub> = <b>4.2327637984</b>, x<sub>3</sub> = <b>&minus;254.5856661982</b>.<br/>"
            "<b>Cholesky FAILS:</b> A &ne; A<super>T</super> (non-symmetric) AND a<sub>33</sub> = &minus;0.9428 &lt; 0, det(A) = &minus;0.166339 &lt; 0 (not positive definite).<br/>"
            "<b>Jacobi &amp; Gauss-Seidel DIVERGE:</b> Spectral radii are &rho;(T<sub>J</sub>) = <b>1.414286 &gt; 1</b> and &rho;(T<sub>GS</sub>) = <b>2.000206 &gt; 1</b>. "
            "Column 3 dominates all three rows (|&minus;0.9701| &gt; 0.2425 and |&minus;0.9428| &gt; 0.4714), so no row permutation can achieve diagonal dominance or &rho; &lt; 1."
        ),
        (
            "3. Problem 3: Bridge Rectifier 150 &mu;F Capacitor ODE (Euler &amp; RK2)",
            "Problem3_Rectifier_Capacitor_ODE.m",
            "figures/fig_a2_problem3.png",
            "<b>Computed Capacitor Voltages at t = 0.00004 s (h = 0.00002 s):</b> Euler = <b>53.306667 V</b>, Heun = <b>26.640000 V</b>, "
            "Midpoint = <b>&minus;0.026667 V</b>, Ralston = <b>17.751111 V</b> (Exact fine-grid reference = <b>15.974118 V</b>).<br/>"
            "<b>Oral Evaluation Key Point:</b> When the rectifier conducts, the RC time constant is &tau; = R*C = 0.04 * 150e-6 = <b>6 &mu;s</b>, which is smaller than h = 20 &mu;s. "
            "Hence k<sub>1</sub>*h jumps to 53.32 V, shutting the diode off (max = 0) at predictor stages. Ralston's (1/3, 2/3) weights yield the closest approximation."
        ),
        (
            "4. Problem 4: Classical RK4 on Singular Initial Value Problem",
            "Problem4_Singular_IVP_RK4.m",
            "figures/fig_a2_problem4.png",
            "<b>RK4 Results (h = 2<super>-7</super>, 128 steps):</b> At t = 0.5, x<sub>RK4</sub> = 0.26102200 vs. exact 0.26179939 (|e| = 7.77e-4). "
            "At t = 1.0, x<sub>RK4</sub> = <b>1.5191251205</b> vs. exact &pi;/2 = <b>1.5707963268</b> (|e| = 5.17e-2).<br/>"
            "<b>Oral Evaluation Key Point:</b> Two singularities govern the error: (1) f(t,x) is non-Lipschitz at (0,0), creating a Step-1 local error of h<super>2</super>/6 = 1.02e-5; "
            "(2) as t &rarr; 1<super>&minus;</super>, x(t)/t &rarr; &pi;/2 so sec(x/t) &rarr; +&infin; (vertical tangent in x(t) = t arcsin t)."
        ),
        (
            "5. Problem 5: Two-Path M/M/1 Network Delay Convexity &amp; Newton Method",
            "Problem5_Network_Delay_Optimization.m",
            "figures/fig_a2_problem5.png",
            "<b>Symbolic Hessian:</b> H<sub>F</sub> = diag( 2c<sub>1</sub>/[H(c<sub>1</sub>&minus;x<sub>1,1</sub>)<super>3</super>], 2c<sub>2</sub>/[H(c<sub>2</sub>&minus;x<sub>1,2</sub>)<super>3</super>] ) -- strictly positive definite for 0 &le; x<sub>1,1</sub> &lt; 7 and 0 &le; x<sub>1,2</sub> &lt; 3 &rarr; F is strictly convex.<br/>"
            "<b>Optimal Traffic Split (H = 5 Mbps):</b> Converges quadratically in 5 Newton steps to <b>x<sub>1,1</sub>* = 4.0576564512 Mbps</b>, "
            "<b>x<sub>1,2</sub>* = 0.9423435488 Mbps</b>, minimum network delay <b>F* = 0.3862519322</b>."
        ),
    ]

    for heading, script_name, fig_name, summary_html in problems:
        fig_path = str(BASE_DIR / fig_name)
        story.append(Paragraph(heading, h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
        story.append(make_callout(summary_html))
        story.append(Spacer(1, 4))

        if os.path.exists(fig_path):
            story.append(KeepTogether([
                Image(fig_path, width=480, height=184),
                Paragraph(f"Diagnostic Visualization for {escape(script_name)}", caption_style)
            ]))

        code_text = load_script(script_name)
        for flow in make_code_flowables(script_name, code_text, chunk_size=38):
            story.append(flow)
            story.append(Spacer(1, 3))
        story.append(PageBreak())

    story.append(Paragraph("6. Master Automation Script &amp; Execution Instructions", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=5))
    for flow in make_code_flowables("run_all.m", load_script("run_all.m"), chunk_size=38):
        story.append(flow)
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>How to Run in MATLAB or Python:</b><br/>"
        "1. Problems 1--5 Batch CLI: <code>matlab -batch \"cd('MATH502_Assignment2_Submission'); run_all\"</code><br/>"
        "2. Problem 6 (Python / NumPy / PyTorch): <code>python MATH502_Assignment2_Submission/Problem6_MNIST_MLP_Regression.py</code>",
        body_style
    ))
    story.append(PageBreak())

    # Section 7: Problem 6
    e1 = p6["exp1"]
    e2 = p6["exp2"]
    e3 = p6["exp3"]
    e4 = p6["exp4"]
    e5 = p6["exp5"]
    ft = p6["final_test"]
    best_wd = max(e4["wd_sweep"], key=lambda r: r["final_val_acc"])
    p6_summary = (
        "<b>Strict Split &amp; Scaling Order:</b> 70,000 mnist_784 samples split into 50,000 train, 10,000 stratified validation, and 10,000 untouched test BEFORE dividing by 255.<br/>"
        f"<b>Exp 1 (5k, 35 ep):</b> Mini-Batch SGD (B=64, 2765 steps) reaches <b>{e1['sgd_mlp']['val_acc'][-1]*100:.2f}%</b> vs. Full-Batch GD (35 steps) <b>{e1['gd_mlp']['val_acc'][-1]*100:.2f}%</b>.<br/>"
        f"<b>Exp 2 (Formulation A vs. B):</b> 10D One-Hot MSE reaches <b>{e2['mlp_oh']['val_acc'][-1]*100:.2f}%</b> vs. 1D Scalar MSE <b>{e2['mlp_sc']['val_acc'][-1]*100:.2f}%</b> (artificial ordinal penalty).<br/>"
        f"<b>Exp 3 &amp; 4:</b> 2-Hidden ReLU [784,128,64,10] reaches <b>{max(e3['arch_2_relu']['val_acc'])*100:.2f}%</b>; LR=2.00 diverges (NaN); best weight decay &lambda;={best_wd['weight_decay']:g} reaches <b>{best_wd['final_val_acc']*100:.2f}%</b>.<br/>"
        f"<b>Exp 5 (Bonus) &amp; Held-Out Test (10k):</b> NumPy Vanilla SGD matches PyTorch Autograd ({e5['numpy_vanilla']['val_acc'][-1]*100:.2f}% vs. {e5['pytorch_vanilla']['val_acc'][-1]*100:.2f}%, Val MSE {e5['numpy_vanilla']['val_mse'][-1]:.5f} vs. {e5['pytorch_vanilla']['val_mse'][-1]:.5f}); "
        f"Closed-Form Ridge scores <b>{ft['linear_ridge']['test_acc']*100:.2f}%</b> in {e5['closed_form_ridge']['elapsed_s']:.2f}s; "
        f"NumPy Momentum (&beta;=0.9) + Cosine LR achieves <b>{ft['best_mlp']['test_acc']*100:.2f}%</b> test accuracy (Test MSE = {ft['best_mlp']['test_mse']:.5f})."
    )
    story.append(Paragraph("7. Problem 6 (Bonus): Multi-Layer Regression &amp; Gradient Optimization on MNIST", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=1, spaceAfter=4))
    story.append(make_callout(p6_summary))
    story.append(Spacer(1, 4))

    p6_figs = [
        ("fig_a2_problem6_optim.png", "Exp 1 (SGD vs. Full-Batch GD) and Exp 2 (One-Hot vs. Scalar MSE)"),
        ("fig_a2_problem6_arch_reg.png", "Exp 3a (Depth/Activation), Exp 3b (LR Stability), and Exp 4 (L2 Weight Decay)"),
        ("fig_a2_problem6_bonus_test.png", "Exp 5 (NumPy/PyTorch Parity & Momentum+Cosine), Confusion Matrix (97.76%), and Ridge Filters"),
    ]
    for fname, cap in p6_figs:
        fpath = str(FIG_DIR / fname)
        if os.path.exists(fpath):
            story.append(KeepTogether([
                Image(fpath, width=490, height=168),
                Paragraph(cap, caption_style)
            ]))
            story.append(Spacer(1, 3))

    p6_code = load_script("Problem6_MNIST_MLP_Regression.py")
    wrapped_lines = []
    for ln in p6_code.splitlines():
        if len(ln) <= 98:
            wrapped_lines.append(ln)
        else:
            wrapped_lines.extend(textwrap.wrap(ln, width=98, subsequent_indent="    "))
    for flow in make_code_flowables("Problem6_MNIST_MLP_Regression.py", "\n".join(wrapped_lines), chunk_size=38):
        story.append(flow)
        story.append(Spacer(1, 3))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Comprehensive Guide PDF built successfully: {pdf_filename}")


if __name__ == '__main__':
    build_pdf()
