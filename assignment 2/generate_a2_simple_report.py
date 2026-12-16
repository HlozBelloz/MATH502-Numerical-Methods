"""
Simple Black-and-White Student Report Generator for MATH502 Assignment 2.
Generates both an editable Microsoft Word (.docx) file and a matching PDF (.pdf).
Optional: pass --handwritten <path.pdf> to append handwritten answers to the PDF.
"""

import argparse
import json
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
import pymupdf
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "figures"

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


def build_sections(p6):
    """Returns plain-text, student-style structured content (pure ASCII, no em-dashes)."""
    e1 = p6["exp1"]
    e2 = p6["exp2"]
    e3 = p6["exp3"]
    e4 = p6["exp4"]
    e5 = p6["exp5"]
    ft = p6["final_test"]

    return [
        {
            "type": "cover",
            "lines": [
                ("German University in Cairo (GUC)", True, 14),
                ("Faculty of Information Engineering and Technology", False, 11),
                ("", False, 11),
                ("MATH502: Numerical Methods", True, 14),
                ("Assignment 2 Report", True, 16),
                ("", False, 11),
                ("Course Instructor: Dr. Mohammad Shehab", False, 11),
                ("Teaching Assistant: Eng. Bahaaeldin Ibrahim", False, 11),
                ("", False, 11),
                ("Student 1: Mazen Altelbany", False, 11),
                ("ID: 64-12371 | Tutorial: T-04", False, 11),
                ("", False, 11),
                ("Student 2: Yahia Talaat", False, 11),
                ("ID: 64-3581 | Tutorial: T-02", False, 11),
                ("", False, 11),
                ("Submission Date: December 15, 2026", False, 11),
            ],
        },
        {
            "type": "section",
            "title": "Programming Language Choice",
            "blocks": [
                (
                    "p",
                    "For Problems 1 to 5, we chose MATLAB because we are in the 5th semester "
                    "and we are already learning the language, so it seemed to be the easiest "
                    "option for us. For Problem 6, we chose Python as instructed by the TA "
                    "Eng. Bahaaeldin.",
                ),
            ],
        },
        {
            "type": "section",
            "title": "Problem 1: Spectrum Envelope Derivatives",
            "blocks": [
                (
                    "p",
                    "Given f(x) = ln(g(x)) where g(x) = 50x^2 + 3 sin(x) - e^(cos x) + pi^(2x), "
                    "we found the first and second derivatives analytically and compared them "
                    "with O(h^2) forward and centered differences at x = 0.5 using h = 0.05.",
                ),
                (
                    "p",
                    "Part (a) Analytical derivatives:\n"
                    "g'(x) = 100x + 3 cos(x) + sin(x) * e^(cos x) + 2 ln(pi) * pi^(2x)\n"
                    "g''(x) = 100 - 3 sin(x) + (cos(x) - sin^2(x)) * e^(cos x) + 4 (ln(pi))^2 * pi^(2x)\n"
                    "f'(x) = g'(x) / g(x)\n"
                    "f''(x) = (g''(x) * g(x) - (g'(x))^2) / (g(x))^2",
                ),
                (
                    "p",
                    "At x = 0.5 (in radians): g(0.5) = 14.6747907248, g'(0.5) = 60.9783537617, "
                    "and g''(0.5) = 116.5866277240. This gives f'(0.5) = 4.1553133469 and "
                    "f''(0.5) = -9.3219414231.",
                ),
                (
                    "p",
                    "Part (b) Forward difference O(h^2) with h = 0.05:\n"
                    "f'_fwd(x) = (-f(x + 2h) + 4 f(x + h) - 3 f(x)) / (2h)\n"
                    "f'_fwd(x) = -10 f(x + 0.10) + 40 f(x + 0.05) - 30 f(x)\n"
                    "At x = 0.5: f'_fwd(0.5) = 4.1255273373.",
                ),
                (
                    "p",
                    "Part (c) Centered difference O(h^2) with h = 0.05:\n"
                    "f'_cen(x) = (f(x + h) - f(x - h)) / (2h)\n"
                    "f'_cen(x) = 10 f(x + 0.05) - 10 f(x - 0.05)\n"
                    "At x = 0.5: f'_cen(0.5) = 4.1749256779.",
                ),
                (
                    "table",
                    [
                        ["Method", "Value at x = 0.5", "Absolute Error"],
                        ["Analytical f'(0.5)", "4.1553133469", "0 (exact)"],
                        ["Analytical f''(0.5)", "-9.3219414231", "0 (exact)"],
                        ["Forward O(h^2) f'(0.5)", "4.1255273373", "0.02978601"],
                        ["Centered O(h^2) f'(0.5)", "4.1749256779", "0.01961233"],
                    ],
                ),
                (
                    "p",
                    "Note: At x = 0, g(0) = 1 - e = -1.7183 is negative, so ln(g(x)) is only "
                    "real for x > 0.135824. For the graph we plotted x from 0.20 to 1.00. "
                    "Centered difference gave a smaller error than forward difference at x = 0.5.",
                ),
                ("img", "fig_a2_problem1.png", "Figure 1: Problem 1 function, derivatives, and errors."),
                ("link", "Problem 1 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 2: Surface Shape Linear System",
            "blocks": [
                (
                    "p",
                    "We need to solve Ax = b where:\n"
                    "Row 1: 0.2425 x1 + 0 x2 - 0.9701 x3 = 247\n"
                    "Row 2: 0 x1 + 0.2425 x2 - 0.9701 x3 = 248\n"
                    "Row 3: -0.2357 x1 - 0.2357 x2 - 0.9428 x3 = 239",
                ),
                (
                    "p",
                    "Part (a) Gauss Elimination: Works. Forward elimination and back substitution "
                    "give x1 = 0.1090524582, x2 = 4.2327637984, x3 = -254.5856661982.",
                ),
                (
                    "p",
                    "Part (b) Cholesky Factorization: Not possible. Cholesky needs the matrix A "
                    "to be symmetric and positive definite. Here A is not symmetric "
                    "(a13 = -0.9701 does not equal a31 = -0.2357) and it is not positive definite "
                    "(a33 = -0.9428 < 0 and det(A) = -0.166339 < 0).",
                ),
                (
                    "p",
                    "Part (c) LU Factorization: Works. Using Doolittle LU factorization (L has 1s "
                    "on the diagonal), we get y = [247, 248, 720.11958763]^T and the same exact "
                    "solution: x1 = 0.1090524582, x2 = 4.2327637984, x3 = -254.5856661982.",
                ),
                (
                    "p",
                    "Parts (d) and (e) Jacobi and Gauss-Seidel (starting from X = {0, 0, 0}): "
                    "Both methods diverge and cannot solve the system. The matrix is not diagonally "
                    "dominant in rows 1 and 2 (|0.2425| < |-0.9701|). The spectral radius is "
                    "1.414286 for Jacobi and 2.000206 for Gauss-Seidel, which are both greater "
                    "than 1, so the error grows larger every iteration.",
                ),
                (
                    "table",
                    [
                        ["Method", "Works?", "Result / Reason"],
                        ["(a) Gauss Elimination", "Yes", "x = [0.1091, 4.2328, -254.5857]^T"],
                        ["(b) Cholesky", "No", "Matrix is not symmetric and not positive definite"],
                        ["(c) LU Factorization", "Yes", "x = [0.1091, 4.2328, -254.5857]^T"],
                        ["(d) Jacobi", "No", "Diverges, spectral radius = 1.4143 > 1"],
                        ["(e) Gauss-Seidel", "No", "Diverges, spectral radius = 2.0002 > 1"],
                    ],
                ),
                ("img", "fig_a2_problem2.png", "Figure 2: Problem 2 Jacobi/Gauss-Seidel divergence and direct solutions."),
                ("link", "Problem 2 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 3: Rectifier Capacitor ODE",
            "blocks": [
                (
                    "p",
                    "Given C = 150 uF, v(0) = 0, and dv/dt = (1 / 150e-6) * (-0.1 + max((|18 cos(120 pi t)| - 2 - v) / 0.04, 0)), "
                    "we solved for v(0.00004 s) with step size h = 0.00002 s (2 steps).",
                ),
                (
                    "p",
                    "At t = 0 and v = 0, the initial slope is k1 = 2,666,000 V/s. Whenever the "
                    "voltage goes above 16 V, the diode turns off (max term becomes 0) and the "
                    "slope becomes -666.6667 V/s.",
                ),
                (
                    "table",
                    [
                        ["Method", "Weights (a1, a2, p1)", "v(0.00002 s)", "v(0.00004 s)"],
                        ["Euler (Part a)", "(1, 0, -)", "53.320000 V", "53.306667 V"],
                        ["RK2 Heun (Part b)", "(1/2, 1/2, 1)", "26.653333 V", "26.640000 V"],
                        ["RK2 Midpoint (Part b)", "(0, 1, 1/2)", "-0.013333 V", "-0.026667 V"],
                        ["RK2 Ralston (Part b)", "(1/3, 2/3, 3/4)", "17.764444 V", "17.751111 V"],
                    ],
                ),
                (
                    "p",
                    "Comment: The true reference voltage at t = 0.00004 s (using a very small "
                    "step size) is 15.9741 V. Because the charging time constant is R*C = 6 us "
                    "which is smaller than our step size h = 20 us, Euler overshoots to 53.31 V. "
                    "Ralston's RK2 gave the closest result (17.75 V).",
                ),
                ("img", "fig_a2_problem3.png", "Figure 3: Problem 3 capacitor voltage using Euler and RK2 methods."),
                ("link", "Problem 3 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 4: Fourth-Order Runge-Kutta (RK4) on Singular IVP",
            "blocks": [
                (
                    "p",
                    "We solved x' = x/t + t sec(x/t) with x(0) = 0 and f(0, 0) = 0 from t = 0 to "
                    "t = 1 using classical RK4 and step size h = 2^(-7) = 0.0078125 (128 steps). "
                    "The exact solution is x(t) = t arcsin(t).",
                ),
                (
                    "table",
                    [
                        ["Step", "Time t", "RK4 x(t)", "Exact t arcsin(t)", "Absolute Error"],
                        ["1", "0.0078125", "0.0000508631", "0.0000610358", "1.0173e-05"],
                        ["32", "0.2500000", "0.0628223126", "0.0631700638", "3.4775e-04"],
                        ["64", "0.5000000", "0.2610220000", "0.2617993878", "7.7739e-04"],
                        ["96", "0.7500000", "0.6345208735", "0.6360465592", "1.5257e-03"],
                        ["127", "0.9921875", "1.4241394647", "1.4344201563", "1.0281e-02"],
                        ["128", "1.0000000", "1.5191251205", "1.5707963268", "5.1671e-02"],
                    ],
                ),
                (
                    "p",
                    "Comment: The RK4 curve matches the exact curve closely for most of the "
                    "interval. Near t = 1, the error grows to 0.05167 because x/t gets close to "
                    "pi/2, so sec(x/t) becomes very large and the slope goes to infinity.",
                ),
                ("img", "fig_a2_problem4.png", "Figure 4: Problem 4 RK4 solution compared to exact x(t) = t arcsin(t)."),
                ("link", "Problem 4 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 5: Network Delay Convexity and Newton's Method",
            "blocks": [
                (
                    "p",
                    "Given F(x11, x12) = (1/H) * (x11 / (c1 - x11) + x12 / (c2 - x12) + x12 * Dp) "
                    "with c1 = 7 Mbps, c2 = 3 Mbps, and Dp = 0.1.",
                ),
                (
                    "p",
                    "Part (a) Symbolic Hessian Matrix and Convexity:\n"
                    "First derivatives:\n"
                    "dF/dx11 = c1 / (H * (c1 - x11)^2)\n"
                    "dF/dx12 = c2 / (H * (c2 - x12)^2) + Dp / H\n"
                    "Second derivatives (Hessian H_F):\n"
                    "H11 = 2 * c1 / (H * (c1 - x11)^3) = 14 / (H * (7 - x11)^3)\n"
                    "H22 = 2 * c2 / (H * (c2 - x12)^3) = 6 / (H * (3 - x12)^3)\n"
                    "H12 = H21 = 0.",
                ),
                (
                    "p",
                    "For valid link loads (0 <= x11 < 7 and 0 <= x12 < 3) and H > 0, both "
                    "diagonal entries H11 and H22 are strictly positive, and the off-diagonals "
                    "are 0. Therefore the Hessian is positive definite, which tells us that F is "
                    "strictly convex and has one unique global minimum.",
                ),
                (
                    "p",
                    "Part (b) Newton's Method for H = 5 Mbps:\n"
                    "Using the demand constraint x12 = 5 - x11 and starting from x11 = 3.5 Mbps "
                    "(x12 = 1.5 Mbps), Newton's method converged in 5 iterations:",
                ),
                (
                    "table",
                    [
                        ["Iter", "x11 (Mbps)", "x12 (Mbps)", "Delay F(x)", "|Step dx11|"],
                        ["0", "3.5000000000", "1.5000000000", "0.4300000000", "4.0959e-01"],
                        ["1", "3.9095905172", "1.0904094828", "0.3890260778", "1.4204e-01"],
                        ["2", "4.0516307587", "0.9483692413", "0.3862564316", "6.0190e-03"],
                        ["3", "4.0576498000", "0.9423502000", "0.3862519322", "6.6512e-06"],
                        ["4", "4.0576564512", "0.9423435488", "0.3862519322", "7.9267e-12"],
                        ["5", "4.0576564512", "0.9423435488", "0.3862519322", "2.2414e-16"],
                    ],
                ),
                (
                    "p",
                    "Optimal traffic split: x11* = 4.0576564512 Mbps, x12* = 0.9423435488 Mbps, "
                    "and minimum delay F* = 0.3862519322.",
                ),
                ("img", "fig_a2_problem5.png", "Figure 5: Problem 5 delay curve and Newton convergence."),
                ("link", "Problem 5 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Problem 6: Multi-Layer Regression on MNIST",
            "blocks": [
                (
                    "p",
                    "Dataset split: We loaded mnist_784 (70,000 images, 784 pixels each), split "
                    "it into 50,000 training, 10,000 validation, and 10,000 test images (plus a "
                    "5,000 subset for Experiment 1), and then divided pixel values by 255 to get "
                    "values in [0, 1]. The 10,000 test images were only evaluated once at the end.",
                ),
                (
                    "p",
                    "We wrote the neural network forward pass, MSE backpropagation, and gradient "
                    "descent updates from scratch using NumPy, and also tested PyTorch and "
                    "closed-form Ridge regression for comparison.",
                ),
                (
                    "p",
                    "Experiment 1 (Mini-Batch SGD vs Full-Batch GD on 5,000 images, 35 epochs) "
                    "and Experiment 2 (One-Hot 10D vs Scalar 1D on 50,000 images, 15 epochs):",
                ),
                (
                    "table",
                    [
                        ["Experiment / Model", "Val MSE", "Val Accuracy", "Time (s)"],
                        ["Exp 1: MLP Mini-Batch SGD (B=64)", f"{e1['sgd_mlp']['final_val_mse']:.5f}", f"{e1['sgd_mlp']['final_val_acc']*100:.2f}%", f"{e1['sgd_mlp']['elapsed_s']:.2f}"],
                        ["Exp 1: MLP Full-Batch GD (B=5000)", f"{e1['gd_mlp']['final_val_mse']:.5f}", f"{e1['gd_mlp']['final_val_acc']*100:.2f}%", f"{e1['gd_mlp']['elapsed_s']:.2f}"],
                        ["Exp 2: One-Hot [784, 128, 10]", f"{e2['mlp_oh']['final_val_mse']:.5f}", f"{e2['mlp_oh']['final_val_acc']*100:.2f}%", f"{e2['mlp_oh']['elapsed_s']:.2f}"],
                        ["Exp 2: Scalar [784, 128, 1]", f"{e2['mlp_sc']['final_val_mse']:.5f}", f"{e2['mlp_sc']['final_val_acc']*100:.2f}%", f"{e2['mlp_sc']['elapsed_s']:.2f}"],
                    ],
                ),
                (
                    "p",
                    "Comment: Mini-Batch SGD did 2,765 updates while Full-Batch GD only did 35 "
                    "updates in 35 epochs, so SGD reached much higher accuracy (92.68% vs 61.55%). "
                    "One-Hot targets worked much better than Scalar targets (95.61% vs 58.85%) "
                    "because digits are categories, not ordered numbers.",
                ),
                ("img", "fig_a2_problem6_optim.png", "Figure 6: Problem 6 Experiments 1 and 2 results."),
                (
                    "p",
                    "Experiment 3 (Depth, ReLU vs Tanh, Learning Rate) and Experiment 4 (L2 Weight Decay):",
                ),
                (
                    "table",
                    [
                        ["Model / Setting", "Best Val Acc", "Notes"],
                        ["0 Hidden Linear [784, 10]", f"{e3['arch_0_lin']['best_val_acc']*100:.2f}%", "Baseline linear model"],
                        ["1 Hidden ReLU [784, 128, 10]", f"{e3['arch_1_relu']['best_val_acc']*100:.2f}%", "Big jump over linear"],
                        ["1 Hidden Tanh [784, 128, 10]", f"{e3['arch_1_tanh']['best_val_acc']*100:.2f}%", "Slightly lower than ReLU"],
                        ["2 Hidden ReLU [784, 128, 64, 10]", f"{e3['arch_2_relu']['best_val_acc']*100:.2f}%", "Best depth and activation"],
                        ["2 Hidden Tanh [784, 128, 64, 10]", f"{e3['arch_2_tanh']['best_val_acc']*100:.2f}%", "Lower than 2-layer ReLU"],
                        ["LR = 0.01 / 0.05 / 0.2 / 0.5 / 2.0", "87.41% to 96.86%", "LR = 2.0 diverged (NaN)"],
                        ["Weight Decay lambda = 1e-4", f"{e4['wd_sweep'][1]['final_val_acc']*100:.2f}%", "Best regularization (5e-3 underfit at 89.28%)"],
                    ],
                ),
                ("img", "fig_a2_problem6_arch_reg.png", "Figure 7: Problem 6 Experiments 3 and 4 results."),
                (
                    "p",
                    "Experiment 5 (Bonus Comparisons) and Final 10,000 Held-Out Test Results:",
                ),
                (
                    "table",
                    [
                        ["Method", "Val Accuracy", "Test MSE (10k)", "Test Accuracy (10k)"],
                        ["NumPy Vanilla SGD (12 ep)", f"{e5['numpy_vanilla']['final_val_acc']*100:.2f}%", "-", "-"],
                        ["PyTorch Autograd SGD (12 ep)", f"{e5['pytorch_vanilla']['final_val_acc']*100:.2f}%", "-", "-"],
                        ["0-Layer Linear SGD", f"{e3['arch_0_lin']['best_val_acc']*100:.2f}%", f"{ft['linear_sgd']['test_mse']:.5f}", f"{ft['linear_sgd']['test_acc']*100:.2f}%"],
                        ["0-Layer Closed-Form Ridge", f"{e5['closed_form_ridge']['val_acc']*100:.2f}%", f"{ft['linear_ridge']['test_mse']:.5f}", f"{ft['linear_ridge']['test_acc']*100:.2f}%"],
                        ["1-Layer ReLU MLP", f"{e3['arch_1_relu']['best_val_acc']*100:.2f}%", f"{ft['mlp_1hidden_relu']['test_mse']:.5f}", f"{ft['mlp_1hidden_relu']['test_acc']*100:.2f}%"],
                        ["2-Layer NumPy + Momentum + Cosine LR", f"{e5['numpy_momentum_cosine']['best_val_acc']*100:.2f}%", f"{ft['best_mlp']['test_mse']:.5f}", f"{ft['best_mlp']['test_acc']*100:.2f}%"],
                    ],
                ),
                (
                    "p",
                    "Comment: Our NumPy code matched PyTorch closely (95.98% vs 95.97%, same Val MSE "
                    "of 0.01049), showing our manual gradients are right. Adding Momentum (0.9) and "
                    "Cosine learning rate schedule gave 97.76% accuracy on the 10,000 test images.",
                ),
                ("img", "fig_a2_problem6_bonus_test.png", "Figure 8: Problem 6 bonus comparison, test confusion matrix, and linear digit templates."),
                ("link", "Problem 6 Code (Google Drive Link): [PASTE GOOGLE DRIVE LINK HERE]"),
            ],
        },
        {
            "type": "section",
            "title": "Handwritten Answers",
            "blocks": [
                (
                    "p",
                    "[Handwritten solutions PDF pages will be attached starting on the next page.]",
                ),
            ],
        },
    ]


def build_docx(sections, out_docx: Path):
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(10)

    for idx, sec in enumerate(sections):
        if sec["type"] == "cover":
            for text, is_bold, size in sec["lines"]:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(4)
                run = p.add_run(text)
                run.bold = is_bold
                run.font.name = "Calibri"
                run.font.size = Pt(size)
                run.font.color.rgb = RGBColor(0, 0, 0)
            doc.add_page_break()
            continue

        if idx > 1:
            doc.add_page_break()

        h = doc.add_paragraph()
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.line_spacing = 1.5
        h.paragraph_format.space_before = Pt(6)
        h.paragraph_format.space_after = Pt(10)
        h_run = h.add_run(sec["title"])
        h_run.bold = True
        h_run.font.name = "Calibri"
        h_run.font.size = Pt(14)
        h_run.font.color.rgb = RGBColor(0, 0, 0)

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

    doc.save(str(out_docx))
    print(f"Word document saved: {out_docx}")


def build_pdf(sections, out_pdf: Path, handwritten_pdf: Path | None = None):
    temp_pdf = out_pdf.with_suffix(".tmp.pdf") if handwritten_pdf else out_pdf
    doc = SimpleDocTemplate(
        str(temp_pdf),
        pagesize=A4,
        leftMargin=72,
        rightMargin=72,
        topMargin=72,
        bottomMargin=64,
        title="MATH502 Assignment 2 Report",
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

        # Skip placeholder page if we are actually appending the handwritten PDF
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
                    # Keep aspect ratio cleanly
                    from PIL import Image as PILImage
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
    parser = argparse.ArgumentParser(description="Build simple black-and-white Assignment 2 report.")
    parser.add_argument("--handwritten", type=str, default=None, help="Optional path to handwritten answers PDF to append.")
    args = parser.parse_args()

    with open(BASE_DIR / "problem6_results.json", "r", encoding="utf-8") as fh:
        p6 = json.load(fh)

    sections = build_sections(p6)
    out_docx = BASE_DIR / "MATH502_Assignment2_Simple_Report.docx"
    out_pdf = BASE_DIR / "MATH502_Assignment2_Simple_Report.pdf"
    hw_path = Path(args.handwritten) if args.handwritten else None

    build_docx(sections, out_docx)
    build_pdf(sections, out_pdf, handwritten_pdf=hw_path)


if __name__ == "__main__":
    main()
