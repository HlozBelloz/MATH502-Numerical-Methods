r"""
Generates two clean narrative-and-code explanation PDFs modeled on the
NETW504 'Concepts and Code Explained in Full' layout:
  1. assignment 2/MATH502_Assignment2_Concepts_and_Code_Explained.pdf
     (All of Assignment 2: Problems 1-6 + run_all.m)
  2. MATH502_Problems_5_and_6_A1_A2_Explained.pdf
     (Focused guide covering Problems 5 & 6 from both Assignment 1 and Assignment 2)
"""

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT_DIR = Path(__file__).resolve().parent
A1_SUB = ROOT_DIR / "MATH502_Assignment1_Submission"
A2_SUB = ROOT_DIR / "MATH502_Assignment2_Submission"

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", "C:/Windows/Fonts/ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BoldItalic", "C:/Windows/Fonts/arialbi.ttf"))
pdfmetrics.registerFont(TTFont("Consolas", "C:/Windows/Fonts/consola.ttf"))
registerFontFamily(
    "Arial",
    normal="Arial",
    bold="Arial-Bold",
    italic="Arial-Italic",
    boldItalic="Arial-BoldItalic",
)

C_NAVY = colors.HexColor("#1e3a5f")
C_TEXT = colors.HexColor("#111827")
C_MUTED = colors.HexColor("#4b5563")
C_LIGHT_HDR = colors.HexColor("#dde6f0")
C_CODE_BG = colors.HexColor("#f8fafc")
C_BORDER = colors.HexColor("#cbd5e1")
C_ROW_LINE = colors.HexColor("#e2e8f0")


def make_footer_canvas(footer_left_text: str):
    class FooterCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_states = []

        def showPage(self):
            self._saved_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            for state in self._saved_states:
                self.__dict__.update(state)
                self.saveState()
                self.setStrokeColor(C_BORDER)
                self.setLineWidth(0.6)
                self.line(54, 44, A4[0] - 54, 44)
                self.setFont("Arial", 8.2)
                self.setFillColor(C_MUTED)
                self.drawString(54, 31, footer_left_text)
                self.drawRightString(A4[0] - 54, 31, f"Page {self._pageNumber}")
                self.restoreState()
                canvas.Canvas.showPage(self)
            canvas.Canvas.save(self)

    return FooterCanvas


def load_lines(folder: Path, filename: str):
    return (folder / filename).read_text(encoding="utf-8").splitlines()


def slice_code(lines, start_line: int, end_line: int, width: int = 92) -> str:
    out = []
    for ln in range(start_line, min(end_line, len(lines)) + 1):
        raw = lines[ln - 1]
        if len(raw) <= width:
            out.append(raw)
        else:
            wrapped = textwrap.wrap(raw, width=width, subsequent_indent="    ")
            out.extend(wrapped if wrapped else [""])
    return "\n".join(out)


class StyleBook:
    def __init__(self):
        self.usable_w = A4[0] - 108
        self.course = ParagraphStyle(
            "Course", fontName="Arial", fontSize=10.5, leading=14, textColor=C_TEXT, alignment=1, spaceAfter=4
        )
        self.title = ParagraphStyle(
            "Title", fontName="Arial-Bold", fontSize=18, leading=22, textColor=C_TEXT, alignment=1, spaceAfter=6
        )
        self.subtitle = ParagraphStyle(
            "Subtitle", fontName="Arial", fontSize=10.5, leading=14.5, textColor=C_TEXT, alignment=1, spaceAfter=4
        )
        self.meta = ParagraphStyle(
            "Meta", fontName="Arial", fontSize=8.3, leading=12, textColor=C_MUTED, alignment=1, spaceAfter=12
        )
        self.body = ParagraphStyle(
            "Body", fontName="Arial", fontSize=9.6, leading=14.0, textColor=C_TEXT, alignment=0, spaceAfter=7
        )
        self.formula = ParagraphStyle(
            "Formula", fontName="Arial", fontSize=9.5, leading=13.5, textColor=C_TEXT, alignment=1, spaceBefore=3, spaceAfter=8
        )
        self.h1 = ParagraphStyle(
            "H1", fontName="Arial-Bold", fontSize=12.6, leading=16, textColor=C_TEXT, spaceBefore=4, spaceAfter=6, keepWithNext=True
        )
        self.h2 = ParagraphStyle(
            "H2", fontName="Arial-Bold", fontSize=10.4, leading=14, textColor=C_TEXT, spaceBefore=7, spaceAfter=4, keepWithNext=True
        )
        self.code_title = ParagraphStyle(
            "CodeTitle", fontName="Arial-Bold", fontSize=10.2, leading=13.5, textColor=C_TEXT, spaceBefore=6, spaceAfter=4, keepWithNext=True
        )
        self.code = ParagraphStyle(
            "Code", fontName="Consolas", fontSize=7.4, leading=9.8, textColor=C_TEXT
        )
        self.toc_hdr = ParagraphStyle(
            "TocHdr", fontName="Arial-Bold", fontSize=9.2, leading=12, textColor=C_TEXT, alignment=0
        )
        self.toc_cell = ParagraphStyle(
            "TocCell", fontName="Arial", fontSize=9.0, leading=12, textColor=C_TEXT, alignment=0
        )
        self.bullet = ParagraphStyle(
            "Bullet", fontName="Arial", fontSize=9.5, leading=13.6, textColor=C_TEXT, leftIndent=12, firstLineIndent=-8, spaceAfter=4
        )


def add_section_heading(story, sb: StyleBook, text: str):
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.1, color=C_NAVY, spaceBefore=2, spaceAfter=5))
    story.append(Paragraph(text, sb.h1))


def add_code_block(story, sb: StyleBook, title: str, code_text: str, chunk_lines: int = 58):
    story.append(Paragraph(title, sb.code_title))
    all_lines = code_text.splitlines()
    for start in range(0, len(all_lines), chunk_lines):
        chunk = "\n".join(all_lines[start : start + chunk_lines])
        t = Table([[Preformatted(chunk, sb.code)]], colWidths=[sb.usable_w])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), C_CODE_BG),
            ("BOX", (0, 0), (-1, -1), 0.7, C_BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(t)
        story.append(Spacer(1, 5))


def add_contents_table(story, sb: StyleBook, toc_rows):
    story.append(Paragraph("<b>Contents</b>", sb.h2))
    data = [[Paragraph("Section", sb.toc_hdr), Paragraph("Topic", sb.toc_hdr)]]
    for sec_num, topic in toc_rows:
        data.append([Paragraph(str(sec_num), sb.toc_cell), Paragraph(topic, sb.toc_cell)])
    t = Table(data, colWidths=[56, sb.usable_w - 56], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_LIGHT_HDR),
        ("LINEABOVE", (0, 0), (-1, 0), 1.1, C_NAVY),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, C_NAVY),
        ("LINEBELOW", (0, 1), (-1, -2), 0.4, C_ROW_LINE),
        ("LINEBELOW", (0, -1), (-1, -1), 1.1, C_NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 3.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.8),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))


def add_simple_table(story, sb: StyleBook, headers, rows, col_widths):
    data = [[Paragraph(h, sb.toc_hdr) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), sb.toc_cell) for c in row])
    t = Table(data, colWidths=col_widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_LIGHT_HDR),
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, C_NAVY),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, C_NAVY),
        ("LINEBELOW", (0, 1), (-1, -2), 0.4, C_ROW_LINE),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, C_NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))


# =============================================================================
# REUSABLE PROBLEM BUILDERS (exact code + concepts + walkthrough)
# =============================================================================
def append_a1_problem5(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A1_SUB, "Problem5_Packet_Latency.m")
    add_section_heading(story, sb, f"{sec_num}. Assignment 1, Problem 5: Packet Latency Interpolation &amp; Extrapolation")
    story.append(Paragraph(
        "This problem models network packet latency L(x) (in milliseconds) from seven measured packet sizes "
        "spanning 150 kB to 400 kB: x = [150, 200, 230, 260, 300, 340, 400] kB and y = [2.10, 2.85, 3.35, 3.95, 4.90, 6.10, 8.05] ms. "
        "Because there are n = 7 data points, a unique global interpolating polynomial of degree n &minus; 1 = 6 passes through every point:",
        sb.body,
    ))
    story.append(Paragraph(
        "L(x) = c<sub>6</sub>x<super>6</super> + c<sub>5</sub>x<super>5</super> + c<sub>4</sub>x<super>4</super> + c<sub>3</sub>x<super>3</super> + c<sub>2</sub>x<super>2</super> + c<sub>1</sub>x + c<sub>0</sub>, &nbsp;&nbsp; V c = y",
        sb.formula,
    ))
    story.append(Paragraph(
        "Here V is the 7 &times; 7 <b>Vandermonde matrix</b> whose row i holds descending powers [x<sub>i</sub><super>6</super>, x<sub>i</sub><super>5</super>, ..., 1]. "
        "Because x<sub>i</sub> ranges up to 400, column 1 reaches 400<super>6</super> = 4.096 &times; 10<super>15</super> while column 7 equals 1, "
        "creating severe numerical ill-conditioning (cond(V) &approx; 2.26 &times; 10<super>19</super>). "
        "To adhere strictly to first-principles rules, the script builds V via nested loops, solves Vc = y via custom Gaussian Elimination with Partial Pivoting, "
        "and evaluates L(x) via Horner's nested multiplication loop instead of MATLAB's built-in <code>vander</code>, <code>\\</code>, <code>polyfit</code>, or <code>polyval</code>.",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: building the Vandermonde matrix and solving via Gaussian Elimination (Problem5_Packet_Latency.m, lines 17-84)",
        slice_code(lines, 17, 84),
    )
    story.append(Paragraph(
        "Lines 18-20 store the seven packet sizes and latencies as column vectors. Lines 27-32 construct the 7 &times; 7 matrix <code>V</code> explicitly using "
        "<code>V(i, j) = x(i)^(n - j)</code>. Lines 38-44 copy <code>V</code> and <code>y</code> into the 7 &times; 8 augmented matrix <code>Aug = [V | y]</code>. "
        "Inside the elimination loop (lines 47-74), for each pivot column <code>p = 1..6</code>, the code scans rows <code>p+1..7</code> to locate the largest magnitude pivot "
        "(partial pivoting), swaps rows explicitly through a temporary scalar <code>temp</code>, and eliminates all entries below the pivot using <code>factor = Aug(r, p) / Aug(p, p)</code>. "
        "Finally, lines 77-84 perform backward substitution from row <code>n = 7</code> up to row 1 to recover the seven polynomial coefficients <code>c(1)..c(7)</code>.",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: Horner verification at measured points and 3 kB extrapolation analysis (Problem5_Packet_Latency.m, lines 98-139)",
        slice_code(lines, 98, 139),
    )
    story.append(Paragraph(
        "Lines 102-109 verify that the fitted degree-6 polynomial reproduces all seven measured points using Horner's scheme: starting at <code>val = c(1)</code> and iterating "
        "<code>val = val * x(i) + c(k)</code> evaluates L(x) in only 6 multiplications and 6 additions without computing powers explicitly. "
        "Lines 113-121 then evaluate the exact same polynomial at <code>x_target = 3.0</code> kB, yielding <b>&minus;47.85 ms</b> - a physically impossible negative latency. "
        "This demonstrates three classic numerical failures: (1) <b>extrapolation far outside [150, 400] kB</b>, (2) <b>Runge oscillation</b> of high-degree global polynomials, "
        "and (3) <b>ill-conditioning</b> where cond(V) &middot; eps &approx; 5 &times; 10<super>3</super> &gt;&gt; 1 destroys digit reliability. "
        "For small packet sizes, a physical linear model L(x) = ax + b or piecewise spline should be used instead.",
        sb.body,
    ))


def append_a1_problem6(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A1_SUB, "Problem6_Satellite_Energy_Harvesting.m")
    add_section_heading(story, sb, f"{sec_num}. Assignment 1, Problem 6: Satellite-to-Ground Wireless Energy Transfer (WET)")
    story.append(Paragraph(
        "This problem computes the total energy E<sub>h</sub> harvested by a ground Wireless Charging Device (WCD) as a constellation of N low-Earth-orbit satellites "
        "(altitude H = 200 km, M = 8 antennas each, carrier f = 868 MHz) flies overhead. Because the satellite pass is symmetric around zenith (t = 0) across [&minus;T/2, +T/2], "
        "total harvested energy is twice the half-window integral:",
        sb.body,
    ))
    story.append(Paragraph(
        "E<sub>h</sub> = 2 &int;<sub>0</sub><super>T/2</super> [ M N<super>2</super> &mu; / d<super>2</super>(t) ] dt, &nbsp;&nbsp; "
        "d<super>2</super>(t) = (R + H)<super>2</super> + R<super>2</super> &minus; 2(R + H)R cos(&phi;) cos(&omega;t)",
        sb.formula,
    ))
    story.append(Paragraph(
        "Here &mu; = &eta;<sub>h</sub> P<sub>t</sub> G<sub>t</sub> G<sub>r</sub> (&lambda;/(4&pi;))<super>2</super> (&alpha;<sub>s</sub>&beta;<sub>s</sub>) bundles the Friis path gain, "
        "harvesting efficiency (70%), and shadowed Rician fading factor (&alpha;<sub>s</sub>&beta;<sub>s</sub> = 2b<sub>0</sub> + &Omega; = 1.606). "
        "Using the <b>Weierstrass half-angle substitution</b> u = tan(&omega;t/2) with dt = (2/&omega;) du/(1+u<super>2</super>) and cos(&omega;t) = (1&minus;u<super>2</super>)/(1+u<super>2</super>) "
        "converts the integral into an elementary arctangent closed form (for aligned track &phi; = 0):",
        sb.body,
    ))
    story.append(Paragraph(
        "E<sub>h,exact</sub> = [ 4 &mu; M N<super>2</super> / (&omega; H (H + 2R)) ] &middot; arctan( ((H + 2R) / H) &middot; tan(&omega; T<sub>half</sub> / 2) )",
        sb.formula,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: physical constants, orbital velocity, Rician fading, and analytical closed form (Problem6_Satellite_Energy_Harvesting.m, lines 17-78)",
        slice_code(lines, 17, 78),
    )
    story.append(Paragraph(
        "Lines 18-38 convert dB/dBm radio parameters into linear Watts and gain factors (e.g., P<sub>t</sub> = 40 dBm = 10 W, P<sub>th</sub> = &minus;20 dBm = 10 &mu;W). "
        "Lines 41-42 compute circular orbital angular speed &omega; = sqrt(G M<sub>e</sub> / (R + H)<super>3</super>). "
        "Lines 45-50 compute the shadowed Rician parameters &alpha;<sub>s</sub>, &beta;<sub>s</sub> and Friis scaling constant &mu;. "
        "Lines 76-77 define the exact analytical handle <code>closed_form_Eh(N_sat, T_half_val)</code> including the factor of 2 for the symmetric pass.",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: first-principles Trapezoidal, Simpson 1/3, and Monte-Carlo quadrature loop (Problem6_Satellite_Energy_Harvesting.m, lines 83-174)",
        slice_code(lines, 83, 174),
    )
    story.append(Paragraph(
        "The loop sweeps constellation size N = 4, 8, ..., 32. For each N, lines 110-118 compute the cutoff distance d<sub>c</sub> where received power drops to the sensitivity threshold P<sub>th</sub>, "
        "invert the law of cosines (clamping <code>cos_tc</code> to [&minus;1, 1] for safety) to get cutoff angle &theta;<sub>c</sub>, and set half-pass duration <code>T_half = thetac / omega</code>. "
        "Lines 124-131 sample the integrand 1/d<super>2</super>(t) at K + 1 = 101 uniform grid points. Then three custom numerical integrators run from scratch:",
        sb.body,
    ))
    story.append(Paragraph(
        "&bull; <b>Multiple Trapezoidal Rule (lines 134-138):</b> weights endpoints by 0.5 and interior points by 1, giving O(&Delta;t<super>2</super>) accuracy (~10<super>-4</super>% relative error).",
        sb.bullet,
    ))
    story.append(Paragraph(
        "&bull; <b>Composite Simpson's 1/3 Rule (lines 141-149):</b> uses <code>if mod(k - 1, 2) == 1</code> to alternate weights 4 and 2 on odd/even interior nodes, achieving O(&Delta;t<super>4</super>) accuracy (~10<super>-8</super>% relative error).",
        sb.bullet,
    ))
    story.append(Paragraph(
        "&bull; <b>Monte-Carlo Integration (lines 152-158):</b> draws M<sub>mc</sub> = 10,000 uniform random times on [0, T<sub>half</sub>] and averages 1/d<super>2</super>(t), yielding stochastic O(1/sqrt(M)) errors around 0.2%-2.8%. "
        "Total harvested energy scales rapidly with N<super>2</super> &middot; T(N), rising from <b>1.48 mJ</b> at N = 4 to <b>137.22 mJ</b> at N = 32.",
        sb.bullet,
    ))


def append_a2_problem1(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "Problem1_Spectrum_Derivatives.m")
    add_section_heading(story, sb, f"{sec_num}. Problem 1: Smoothly Windowed Spectrum Envelope Derivatives")
    story.append(Paragraph(
        "We analyse the prototype spectrum envelope f(x) = ln(g(x)) on 0 &le; x &le; 1 where g(x) = 50x<super>2</super> + 3 sin x &minus; e<super>cos x</super> + &pi;<super>2x</super>. "
        "Using d(e<super>cos x</super>)/dx = &minus;sin(x) e<super>cos x</super> and d(&pi;<super>2x</super>)/dx = 2 ln(&pi;) &pi;<super>2x</super>, the chain and quotient rules give:",
        sb.body,
    ))
    story.append(Paragraph(
        "f'(x) = g'(x) / g(x), &nbsp;&nbsp;&nbsp; f''(x) = [ g''(x) g(x) &minus; (g'(x))<super>2</super> ] / [ g(x) ]<super>2</super>",
        sb.formula,
    ))
    story.append(Paragraph(
        "At x = 0.5 rad, g(0.5) = 14.6747907248, g'(0.5) = 60.9783537617, and g''(0.5) = 116.5866277240, producing exact derivatives "
        "<b>f'(0.5) = 4.1553133469</b> and <b>f''(0.5) = &minus;9.3219414231</b>. "
        "To approximate f'(x) numerically with second-order O(h<super>2</super>) accuracy at h = 0.05, Taylor series cancellation gives the 3-point forward stencil "
        "f'<sub>fwd</sub>(x) = [&minus;f(x+2h) + 4f(x+h) &minus; 3f(x)] / (2h) (leading error +(h<super>2</super>/3)f'''(&xi;)) and the symmetric 2-point centered stencil "
        "f'<sub>cen</sub>(x) = [f(x+h) &minus; f(x&minus;h)] / (2h) (leading error &minus;(h<super>2</super>/6)f'''(&eta;)).",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: analytical derivative handles and O(h^2) stencil evaluations at x = 0.5 (Problem1_Spectrum_Derivatives.m, lines 17-99)",
        slice_code(lines, 17, 99),
    )
    story.append(Paragraph(
        "Lines 19-28 define anonymous function handles for g, g', g'', f, f'<sub>exact</sub>, and f''<sub>exact</sub> (noting that MATLAB's <code>log(pi)</code> is the natural logarithm ln &pi;). "
        "Lines 62-66 evaluate the 3-point forward stencil at x = 0.50, 0.55, 0.60, giving <b>4.1255273373</b> (absolute error <b>2.9786 &times; 10<super>-2</super></b>, 0.7168%). "
        "Lines 80-81 reuse <code>f_xh = f(0.55)</code> and evaluate <code>f_xmh = f(0.45)</code> for the centered stencil, giving <b>4.1749256779</b> "
        "(absolute error <b>1.9612 &times; 10<super>-2</super></b>, 0.4720% - roughly 1.52&times; more accurate because h<super>2</super>/6 is half of h<super>2</super>/3).",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: real-valued passband grid loop and error plotting (Problem1_Spectrum_Derivatives.m, lines 101-135)",
        slice_code(lines, 101, 135),
    )
    story.append(Paragraph(
        "An important mathematical subtlety appears at x = 0: g(0) = 1 &minus; e = &minus;1.7183 &lt; 0, and g(x) only becomes positive for x &gt; 0.135824. "
        "Starting the discrete grid at <code>x_start = 0.20</code> ensures that even the leftmost centered-stencil neighbor x &minus; h = 0.15 stays strictly inside the real domain of ln(g(x)). "
        "The explicit <code>for i = 1:N_grid</code> loop populates all 17 nodes across [0.20, 1.00] and confirms errors shrink monotonically as g(x) grows smoother at higher frequencies.",
        sb.body,
    ))


def append_a2_problem2(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "Problem2_Surface_Shape_LSE.m")
    add_section_heading(story, sb, f"{sec_num}. Problem 2: Photometric Stereo Surface Shape Linear System")
    story.append(Paragraph(
        "Inferring a 3D surface normal from three lighting directions yields the 3 &times; 3 linear system Ax = b with "
        "A = [0.2425, 0, &minus;0.9701; 0, 0.2425, &minus;0.9701; &minus;0.2357, &minus;0.2357, &minus;0.9428] and b = [247; 248; 239]. "
        "We test five classical linear solvers from first principles and prove mathematically which succeed and which fail.",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: Part (a) Gauss Elimination with Partial Pivoting and residual check (Problem2_Surface_Shape_LSE.m, lines 16-104)",
        slice_code(lines, 16, 104),
    )
    story.append(Paragraph(
        "Lines 30-36 assemble the 3 &times; 4 augmented matrix <code>Aug = [A | b]</code> via nested loops. "
        "Lines 39-69 perform forward elimination with partial pivoting (for this matrix, |0.2425| &gt; |&minus;0.2357| in columns 1 and 2, so no row swaps are needed). "
        "Lines 78-85 run backward substitution to obtain the exact solution <b>x = [0.1090524582, 4.2327637984, &minus;254.5856661982]<super>T</super></b>, "
        "and lines 88-98 verify ||Ax &minus; b||<sub>&infin;</sub> &lt; 10<super>-13</super> via explicit loops.",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: Part (b) Cholesky impossibility check and Part (c) Doolittle LU factorization (Problem2_Surface_Shape_LSE.m, lines 108-214)",
        slice_code(lines, 108, 214),
    )
    story.append(Paragraph(
        "Cholesky factorization (A = LL<super>T</super>) strictly requires A to be <b>symmetric</b> and <b>positive definite</b>. "
        "Lines 111-133 check both criteria from scratch: A fails symmetry (|a<sub>13</sub> &minus; a<sub>31</sub>| = 0.7344 &gt; 0) and fails positive definiteness "
        "(a<sub>33</sub> = &minus;0.9428 &lt; 0 and det(A) = &minus;0.166339 &lt; 0), so Cholesky cannot be applied directly to A. "
        "By contrast, because all three leading principal minors are non-zero, Doolittle LU factorization (lines 154-178, setting L<sub>ii</sub> = 1) succeeds cleanly, "
        "producing y = [247, 248, 720.119588]<super>T</super> via forward substitution (lines 190-197) and the identical solution x via back substitution (lines 200-207).",
        sb.body,
    ))

    b3 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b3}: Parts (d) and (e) spectral radius proof and Jacobi vs Gauss-Seidel loops (Problem2_Surface_Shape_LSE.m, lines 220-327)",
        slice_code(lines, 220, 327),
    )
    story.append(Paragraph(
        "Iterative methods converge for every starting vector if and only if the iteration matrix satisfies <b>spectral radius &rho;(T) &lt; 1</b>. "
        "Rows 1 and 2 violate diagonal dominance (|0.2425| &lt; |&minus;0.9701|), and analytically &rho;(T<sub>J</sub>) = sqrt(2&alpha;&beta;) = <b>1.414286 &gt; 1</b> while "
        "&rho;(T<sub>GS</sub>) = 2&alpha;&beta; = <b>2.000206 &gt; 1</b> (doubling the error every step!). "
        "Notice the exact coding contrast between the two loops: Jacobi (lines 253-264) allocates a fresh buffer <code>x_new</code> so all three components use the previous step's vector, "
        "whereas Gauss-Seidel (lines 301-310) updates <code>x_gs(i)</code> in place. Because column 3 dominates every row, no row permutation achieves &rho; &lt; 1 (all 6 permutations either hit a zero diagonal or satisfy &rho; &ge; 1).",
        sb.body,
    ))


def append_a2_problem3(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "Problem3_Rectifier_Capacitor_ODE.m")
    add_section_heading(story, sb, f"{sec_num}. Problem 3: Bridge Rectifier 150 &mu;F Capacitor ODE (Euler &amp; RK2)")
    story.append(Paragraph(
        "The full-wave bridge rectifier charging a C = 150 &mu;F capacitor against a 0.1 A load follows the piecewise-smooth ODE:",
        sb.body,
    ))
    story.append(Paragraph(
        "dv/dt = (1 / 150&times;10<super>-6</super>) &middot; [ &minus;0.1 + max( (|18 cos(120&pi;t)| &minus; 2 &minus; v) / 0.04, 0 ) ], &nbsp;&nbsp; v(0) = 0",
        sb.formula,
    ))
    story.append(Paragraph(
        "We integrate two steps of h = 0.00002 s (20 &mu;s) to reach t = 0.00004 s (40 &mu;s). "
        "The physical insight is <b>stiffness</b>: while conducting, the charging RC time constant is &tau; = R &middot; C = 0.04 &times; 150 &mu;F = <b>6 &mu;s</b>, "
        "which is more than 3&times; smaller than the step size h = 20 &mu;s. At (0, 0), the initial slope is k<sub>1</sub> = 2,666,000 V/s; "
        "any predictor step that overshoots the 16 V diode threshold shuts the rectifier off (max = 0), clamping the slope to constant discharge &minus;666.6667 V/s.",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: Explicit Euler and all three RK2 methods (Heun, Midpoint, Ralston) (Problem3_Rectifier_Capacitor_ODE.m, lines 16-109)",
        slice_code(lines, 16, 109),
    )
    story.append(Paragraph(
        "Lines 17-22 initialize the circuit parameters and compute <code>N_step = round((t_end - t0) / h) = 2</code>. "
        "Euler's loop (lines 34-44) shoots straight along k<sub>1</sub> to 53.32 V on Step 1, then discharges slightly to <b>53.306667 V</b>. "
        "All three RK2 methods share the same Step-1 k<sub>1</sub> = 2,666,000 V/s and hit diode cutoff (k<sub>2</sub> = &minus;666.6667 V/s) at their predictor stage, "
        "so their final answers differ purely by their weights (a<sub>1</sub>, a<sub>2</sub>): Heun (1/2, 1/2) gives <b>26.640000 V</b>, "
        "Midpoint (0, 1) puts 100% weight on k<sub>2</sub> and drops to <b>&minus;0.026667 V</b>, and Ralston (1/3, 2/3, p<sub>1</sub> = 3/4) yields <b>17.751111 V</b> - "
        "the closest to the true fine-grid voltage <b>15.9741 V</b>.",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: 4000-step RK4 reference trajectory and first-principles rectifier RHS (Problem3_Rectifier_Capacitor_ODE.m, lines 110-126 &amp; 163-184)",
        slice_code(lines, 110, 126) + "\n\n" + slice_code(lines, 163, 184),
    )
    story.append(Paragraph(
        "Lines 111-125 run a 4,000-step classical RK4 integration with h<sub>ref</sub> = 10 ns (&lt;&lt; &tau; = 6 &mu;s) to obtain the exact reference v(40 &mu;s) = 15.974118 V. "
        "At the bottom of the script, the local helper <code>rectifier_rhs(t, v, C)</code> implements both the absolute value |18 cos(120&pi;t)| and the diode rectifier max(..., 0) "
        "using explicit <code>if/else</code> branches rather than built-in shortcuts.",
        sb.body,
    ))


def append_a2_problem4(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "Problem4_Singular_IVP_RK4.m")
    add_section_heading(story, sb, f"{sec_num}. Problem 4: Classical 4th-Order Runge-Kutta (RK4) on a Singular IVP")
    story.append(Paragraph(
        "We integrate x' = f(t, x) = x/t + t sec(x/t) on [0, 1] with x(0) = 0, f(0, 0) = 0, and exact binary step h = 2<super>-7</super> = 1/128 = 0.0078125 (N = 128 steps). "
        "The analytical solution is x(t) = t arcsin t. Although classical RK4 is normally O(h<super>4</super>), this IVP contains two boundary singularities: "
        "(1) at (0, 0), f(t, mt) &rarr; m depends on ray slope m (non-Lipschitz), creating a Step-1 error of h<super>2</super>/6 = 1.017 &times; 10<super>-5</super>; "
        "(2) as t &rarr; 1<super>&minus;</super>, x(t)/t = arcsin(t) &rarr; &pi;/2 so sec(x/t) &rarr; +&infin; (vertical tangent), enlarging the endpoint error at t = 1 to 5.167 &times; 10<super>-2</super>.",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: 128-step classical RK4 loop and removable singularity handler (Problem4_Singular_IVP_RK4.m, lines 17-65 &amp; 97-107)",
        slice_code(lines, 17, 65) + "\n\n" + slice_code(lines, 97, 107),
    )
    story.append(Paragraph(
        "Because <code>h = 2.0^(-7)</code> is an exact power of two in IEEE-754 binary floating point, 128 additions land on t = 1.0 with zero rounding drift. "
        "Inside <code>for i = 1:N</code>, lines 38-44 compute the four classical RK4 stage slopes k<sub>1</sub>, k<sub>2</sub>, k<sub>3</sub>, k<sub>4</sub> and advance x<sub>i+1</sub> = x<sub>i</sub> + (h/6)(k<sub>1</sub> + 2k<sub>2</sub> + 2k<sub>3</sub> + k<sub>4</sub>). "
        "In <code>ivp_rhs(t, x)</code> (lines 100-107), the explicit check <code>if (t == 0.0) && (x == 0.0)</code> enforces f(0, 0) = 0 so Step 1's k<sub>1</sub> avoids 0/0 = NaN. "
        "At t = 0.5, RK4 reaches 0.26102200 (exact 0.26179939); at t = 1.0, RK4 reaches <b>1.5191251205</b> vs. exact &pi;/2 = <b>1.5707963268</b>.",
        sb.body,
    ))


def append_a2_problem5(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "Problem5_Network_Delay_Optimization.m")
    add_section_heading(story, sb, f"{sec_num}. Assignment 2, Problem 5: Two-Path M/M/1 Network Delay &amp; Newton Optimization")
    story.append(Paragraph(
        "A two-link M/M/1 network splits total traffic demand H = 5 Mbps across Link 1 (capacity c<sub>1</sub> = 7 Mbps) and Link 2 (capacity c<sub>2</sub> = 3 Mbps with extra propagation penalty D<sub>p</sub> = 0.1). "
        "The overall network delay function is:",
        sb.body,
    ))
    story.append(Paragraph(
        "F(x<sub>1,1</sub>, x<sub>1,2</sub>) = (1/H) [ x<sub>1,1</sub> / (c<sub>1</sub> &minus; x<sub>1,1</sub>) + x<sub>1,2</sub> / (c<sub>2</sub> &minus; x<sub>1,2</sub>) + D<sub>p</sub> x<sub>1,2</sub> ]",
        sb.formula,
    ))
    story.append(Paragraph(
        "Differentiating twice yields diagonal Hessian <b>H<sub>F</sub> = diag( 2c<sub>1</sub> / [H(c<sub>1</sub>&minus;x<sub>1,1</sub>)<super>3</super>], 2c<sub>2</sub> / [H(c<sub>2</sub>&minus;x<sub>1,2</sub>)<super>3</super>] )</b>. "
        "On the physically stable M/M/1 operating domain (0 &le; x<sub>1,1</sub> &lt; 7 and 0 &le; x<sub>1,2</sub> &lt; 3), both diagonal eigenvalues are strictly positive (&lambda;<sub>1</sub>, &lambda;<sub>2</sub> &gt; 0). "
        "Hence H<sub>F</sub> is <b>strictly positive definite</b>, proving F is <b>strictly convex</b> and that any stationary point satisfying x<sub>1,1</sub> + x<sub>1,2</sub> = H is the <b>unique global minimum</b>.",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: analytical gradient/Hessian handles and Sylvester grid verification (Problem5_Network_Delay_Optimization.m, lines 17-65)",
        slice_code(lines, 17, 65),
    )
    story.append(Paragraph(
        "Lines 18-34 define the network constants and exact analytical handles for F, its gradient (dF/dx<sub>1,1</sub>, dF/dx<sub>1,2</sub>), and its 2 &times; 2 diagonal Hessian entries. "
        "Lines 53-64 sweep a dense grid across the stable domain and verify that Sylvester's leading principal minors (&Delta;<sub>1</sub> = H<sub>11</sub> and &Delta;<sub>2</sub> = H<sub>11</sub>H<sub>22</sub>) remain strictly positive everywhere (<code>all_pd = true</code>).",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: equality-constrained KKT Lagrange-Newton while loop (Problem5_Network_Delay_Optimization.m, lines 82-150)",
        slice_code(lines, 82, 150),
    )
    story.append(Paragraph(
        "Enforcing x<sub>1,1</sub> + x<sub>1,2</sub> = 5 requires x<sub>1,1</sub> in (2, 5] so Link 2 stays below 3 Mbps; we start at the feasible midpoint (3.5, 1.5) Mbps. "
        "Inside <code>while k &lt; max_iter</code>, lines 111-115 solve the 3 &times; 3 KKT Lagrange-Newton system in exact closed form without matrix backslash: "
        "<code>dx1 = (-red_g + h22 * rhs_c) / (h11 + h22)</code>, <code>dx2 = rhs_c - dx1</code>, and <code>lam_k = -g1 - h11 * dx1</code>. "
        "Because Newton's method achieves quadratic convergence on strictly convex objectives, the optimality residual |&phi;'| drops from 1.72 &times; 10<super>-1</super> to 1.65 &times; 10<super>-6</super> (iter 3), "
        "1.96 &times; 10<super>-12</super> (iter 4), and 5.55 &times; 10<super>-17</super> (iter 5), converging to <b>x<sub>1,1</sub>* = 4.0576564512 Mbps</b>, <b>x<sub>1,2</sub>* = 0.9423435488 Mbps</b>, and <b>F* = 0.3862519322</b>.",
        sb.body,
    ))


def append_a2_run_all(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "run_all.m")
    add_section_heading(story, sb, f"{sec_num}. Master Automation Script (run_all.m)")
    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: sequential MATLAB runner for Problems 1 through 5 (run_all.m, lines 1-29)",
        slice_code(lines, 1, 29),
    )
    story.append(Paragraph(
        "This 29-line master script executes Problems 1 through 5 sequentially via MATLAB's <code>run(...)</code> command. "
        "Because each problem script starts with <code>clear; clc; close all;</code>, variables never collide across scripts. "
        "Problem 6 is executed independently in Python via <code>python Problem6_MNIST_MLP_Regression.py</code>.",
        sb.body,
    ))


def append_a2_problem6(story, sb: StyleBook, sec_num: int, block_idx: list):
    lines = load_lines(A2_SUB, "Problem6_MNIST_MLP_Regression.py")
    add_section_heading(story, sb, f"{sec_num}. Assignment 2, Problem 6: Multi-Layer Regression &amp; Gradient Optimization on MNIST")
    story.append(Paragraph(
        "Problem 6 extends linear MSE regression to a Multi-Layer Perceptron (MLP) trained on the 70,000-image <code>mnist_784</code> handwritten digit dataset (28 &times; 28 = 784 pixels per image). "
        "For a mini-batch of B samples with k-dimensional targets Y (k = 10 one-hot in Formulation A; k = 1 scalar digit in Formulation B), the L2-regularized MSE objective is:",
        sb.body,
    ))
    story.append(Paragraph(
        "J = (1 / (B k)) ||Y<sub>hat</sub> &minus; Y||<sub>F</sub><super>2</super> + (&lambda; / 2) &Sigma;<sub>l</sub> ||W<super>(l)</super>||<sub>F</sub><super>2</super>",
        sb.formula,
    ))
    story.append(Paragraph(
        "Hidden layers apply ReLU (max(0, Z)) or tanh(Z), while the output layer stays linear (Y<sub>hat</sub> = Z<super>(L)</super>). "
        "Backpropagation starts from &delta;<super>(L)</super> = (2/(B k))(Y<sub>hat</sub> &minus; Y), computes &part;J/&part;W<super>(l)</super> = (H<super>(l&minus;1)</super>)<super>T</super>&delta;<super>(l)</super> + &lambda;W<super>(l)</super>, "
        "and propagates &delta;<super>(l&minus;1)</super> = (&delta;<super>(l)</super>(W<super>(l)</super>)<super>T</super>) &middot; &sigma;'(Z<super>(l&minus;1)</super>) elementwise back through the hidden layers.",
        sb.body,
    ))

    b1 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b1}: leak-free MNIST loading, data assertions, and split-before-scaling (Problem6_MNIST_MLP_Regression.py, lines 58-108)",
        slice_code(lines, 58, 108),
    )
    story.append(Paragraph(
        "<code>load_mnist_data</code> checks for a compressed local NPZ cache and otherwise downloads OpenML <code>mnist_784</code> using <code>parser='liac-arff'</code>. "
        "Before any preprocessing, lines 72-74 assert exact shape <code>(70000, 784)</code>, zero NaN entries, and pixel values inside [0, 255]. "
        "Critically, lines 77-87 split the raw integer arrays <b>before scaling</b>: 60,000 development vs. 10,000 untouched test images, stratified 50,000 train + 10,000 validation, "
        "and a stratified 5,000 subset for Full-Batch GD vs. Mini-Batch SGD. Lines 98-107 then independently scale each split by <code>/ 255.0</code> into float32 [0, 1] and build both 10D one-hot (<code>Y_*_oh</code>) and 1D scalar (<code>Y_*_sc</code>) targets.",
        sb.body,
    ))

    b2 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b2}: NumPyMLP class - He/Xavier init, forward, MSE backprop, and regularized step (Problem6_MNIST_MLP_Regression.py, lines 113-203)",
        slice_code(lines, 113, 203),
    )
    story.append(Paragraph(
        "<code>NumPyMLP</code> implements every layer operation from scratch in NumPy. <code>__init__</code> scales hidden weights by He variance sqrt(2/d<sub>in</sub>) for ReLU or Xavier sqrt(1/d<sub>in</sub>) for Tanh, "
        "sets biases to zero, and allocates velocity buffers <code>vW</code>, <code>vb</code> for optional momentum. "
        "<code>forward(X, store_cache=True)</code> computes <code>Z = H @ W[l] + b[l]</code>, applies ReLU or Tanh on hidden layers, keeps the final layer linear, and caches <code>cache_H</code> and <code>cache_Z</code> for backpropagation. "
        "<code>backward(Y)</code> computes <code>delta = (2 / (B*k)) * (Y_hat - Y)</code>, loops backward to accumulate <code>dW[l]</code> and <code>db[l]</code>, and multiplies by the exact activation derivative "
        "(<code>cache_Z[l - 1] &gt; 0.0</code> for ReLU or <code>1.0 - cache_H[l] ** 2</code> for Tanh). "
        "<code>step()</code> adds L2 weight decay <code>weight_decay * W[l]</code> strictly to weights (never biases) and applies heavy-ball momentum when <code>momentum &gt; 0</code>. "
        "Independent float64 finite-difference gradient checks confirm analytical gradients match numerical derivatives to &lt; 3 &times; 10<super>-10</super>.",
        sb.body,
    ))

    b3 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b3}: unified Mini-Batch SGD / Full-Batch GD training loop with Cosine LR &amp; divergence guard (Problem6_MNIST_MLP_Regression.py, lines 205-261)",
        slice_code(lines, 205, 261),
    )
    story.append(Paragraph(
        "<code>train_numpy_mlp</code> handles both optimization regimes cleanly: when <code>batch_size &gt;= N</code> (Full-Batch GD), <code>batches = [slice(None)]</code> executes one deterministic step per epoch; "
        "otherwise (Mini-Batch SGD, B = 64), <code>rng.permutation(N)</code> shuffles all indices every epoch. "
        "Line 216 implements smooth Cosine Annealing LR down to 0.005 when <code>cosine_lr=True</code>. "
        "Line 228 guards against overflowing runs (such as lr = 2.0) by checking <code>np.isfinite(Y_hat_b).all()</code> and an MSE cap of 10<super>6</super>, cleanly recording <code>diverged = True</code> without stalling.",
        sb.body,
    ))

    b4 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b4}: Bonus Closed-Form Ridge solver and PyTorch Autograd parity benchmark (Problem6_MNIST_MLP_Regression.py, lines 267-350)",
        slice_code(lines, 267, 350),
    )
    story.append(Paragraph(
        "To verify correctness and earn the bonus comparison criteria, Block 4 implements two independent benchmarks. "
        "<code>solve_closed_form_ridge</code> augments X with a column of ones in float64, sets the bias regularization weight to 0, and solves the exact normal equations "
        "(X<sub>aug</sub><super>T</super>X<sub>aug</sub> + (Nk&lambda;/2)R) W<sub>aug</sub>* = X<sub>aug</sub><super>T</super>Y in <b>0.584 s</b> (reaching <b>86.16%</b> test accuracy). "
        "<code>train_pytorch_mlp_parity</code> copies the exact initial weights from <code>NumPyMLP</code> (transposed for <code>nn.Linear</code>) into PyTorch and trains with the exact same mini-batch permutation order: "
        "after 12 epochs, pure NumPy achieves <b>95.98%</b> (Val MSE 0.01049) vs. PyTorch <b>95.97%</b> (Val MSE 0.01049, MSE diff 4.08 &times; 10<super>-6</super>), proving exact gradient parity. "
        "Finally, <code>compute_confusion_and_f1</code> builds the 10 &times; 10 confusion matrix and per-digit Precision, Recall, and F1 from scratch.",
        sb.body,
    ))

    b5 = block_idx[0]; block_idx[0] += 1
    add_code_block(
        story, sb,
        f"Code block {b5}: main experiment pipeline (Experiments 1-5) and single held-out test evaluation (Problem6_MNIST_MLP_Regression.py, lines 488-644)",
        slice_code(lines, 488, 644),
    )
    story.append(Paragraph(
        "<code>main()</code> runs all five experiments strictly on training and validation data: "
        "(1) Mini-Batch SGD (92.68%, 2,765 updates) decisively beats Full-Batch GD (61.55%, 35 updates) on the 5,000 subset; "
        "(2) 10D One-Hot MSE (95.61%) beats 1D Scalar MSE (58.85%) because scalar targets impose an artificial ordinal scale on unrelated digits; "
        "(3) depth lifts accuracy from 84.98% (0-hidden) to 95.71% (1-hidden ReLU) and 96.68% (2-hidden ReLU, outperforming Tanh at 95.36%), while lr = 2.0 diverges; "
        "(4) weight decay &lambda; = 10<super>-4</super> shrinks ||W||<sub>F</sub> from 19.98 to 16.16 and raises validation accuracy to 96.38%; and "
        "(5) adding Momentum (&beta; = 0.9) + Cosine LR reaches 97.85% validation accuracy. "
        "Only at lines 608-632 is the untouched 10,000-image test set evaluated once, achieving <b>97.76% accuracy</b> (Test MSE = <b>0.00513</b>).",
        sb.body,
    ))


def build_pdf_1_assignment2_full():
    sb = StyleBook()
    out_path = ROOT_DIR / "assignment 2" / "MATH502_Assignment2_Concepts_and_Code_Explained.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=52,
        bottomMargin=56,
        title="MATH502 Assignment 2 - Concepts and Code Explained in Full",
        author="Mazen Altelbany & Yahia Talaat",
    )
    story = []
    story.append(Paragraph("MATH502: Numerical Methods", sb.course))
    story.append(Paragraph("Concepts and Code of Assignment 2, Explained in Full", sb.title))
    story.append(Paragraph("Problems 1 through 6 (MATLAB &amp; Python)", sb.subtitle))
    story.append(Paragraph(
        "Instructor: Dr. Mohammad Shehab &middot; TA: Eng. Bahaaeldin Ibrahim &middot; "
        "Mazen Altelbany (64-12371, T-04) &middot; Yahia Talaat (64-3581, T-02)",
        sb.meta,
    ))
    story.append(Paragraph(
        "This document explains every mathematical idea, numerical method, and code block in our Assignment 2 submission. "
        "It is written for a reader preparing for the in-person individual evaluation who wants to understand why each algorithm works, "
        "why certain methods fail or diverge, and exactly what every block of code computes. Each section first presents the problem and "
        "core formulas, then displays the exact code block from the submission scripts followed by a line-by-line narrative walkthrough.",
        sb.body,
    ))
    story.append(Paragraph(
        "Problems 1 through 5 are implemented strictly from first principles in MATLAB R2026a using explicit loops and conditionals without "
        "black-box solvers. Problem 6 is implemented from first principles in Python using classical NumPy (forward pass, MSE backpropagation, "
        "L2 weight decay, heavy-ball momentum, and cosine annealing LR) and independently cross-checked against PyTorch autograd and closed-form Ridge normal equations.",
        sb.body,
    ))

    toc_rows = [
        ("1", "Problem 1: Smoothly Windowed Spectrum Envelope Derivatives (MATLAB)"),
        ("2", "Problem 2: Photometric Stereo Surface Shape Linear System (MATLAB)"),
        ("3", "Problem 3: Bridge Rectifier 150 uF Capacitor ODE - Euler &amp; RK2 (MATLAB)"),
        ("4", "Problem 4: Classical 4th-Order Runge-Kutta (RK4) on Singular IVP (MATLAB)"),
        ("5", "Problem 5: Two-Path M/M/1 Network Delay Convexity &amp; Newton Method (MATLAB)"),
        ("6", "Master Automation Script (run_all.m)"),
        ("7", "Problem 6 (Bonus): Multi-Layer Regression &amp; Gradient Optimization on MNIST (Python)"),
    ]
    add_contents_table(story, sb, toc_rows)

    block_idx = [1]
    append_a2_problem1(story, sb, 1, block_idx)
    append_a2_problem2(story, sb, 2, block_idx)
    append_a2_problem3(story, sb, 3, block_idx)
    append_a2_problem4(story, sb, 4, block_idx)
    append_a2_problem5(story, sb, 5, block_idx)
    append_a2_run_all(story, sb, 6, block_idx)
    append_a2_problem6(story, sb, 7, block_idx)

    doc.build(story, canvasmaker=make_footer_canvas("MATH502 Assignment 2 - Concepts and code explained - Mazen & Yahia"))
    print(f"Built PDF 1: {out_path}")


def build_pdf_2_problems_5_and_6():
    sb = StyleBook()
    out_path = ROOT_DIR / "MATH502_Problems_5_and_6_A1_A2_Explained.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=52,
        bottomMargin=56,
        title="MATH502 Problems 5 and 6 (Assignments 1 & 2) - Concepts and Code Explained",
        author="Mazen Altelbany & Yahia Talaat",
    )
    story = []
    story.append(Paragraph("MATH502: Numerical Methods", sb.course))
    story.append(Paragraph("Problems 5 &amp; 6 (Assignments 1 and 2), Explained in Full", sb.title))
    story.append(Paragraph("Focused Concepts, Formulas, and Complete Code Walkthrough", sb.subtitle))
    story.append(Paragraph(
        "Instructor: Dr. Mohammad Shehab &middot; TA: Eng. Bahaaeldin Ibrahim &middot; "
        "Mazen Altelbany (64-12371, T-04) &middot; Yahia Talaat (64-3581, T-02)",
        sb.meta,
    ))
    story.append(Paragraph(
        "This focused study guide brings together Problems 5 and 6 from both Assignment 1 and Assignment 2 in one standalone document. "
        "These four problems cover the most mathematically rich engineering topics in the course: ill-conditioned Vandermonde polynomial interpolation "
        "and extrapolation failure (A1 Problem 5), satellite wireless energy transfer closed-form integration and numerical quadrature (A1 Problem 6), "
        "strictly convex M/M/1 network delay optimization via KKT Lagrange-Newton (A2 Problem 5), and first-principles multi-layer neural network regression "
        "on MNIST with PyTorch parity and closed-form Ridge verification (A2 Problem 6).",
        sb.body,
    ))
    story.append(Paragraph(
        "Every section explains the underlying mathematics and engineering intuition first, then displays the exact code blocks exactly as submitted "
        "followed by clear walkthroughs of each loop, matrix equation, and numerical outcome.",
        sb.body,
    ))

    toc_rows = [
        ("1", "Assignment 1, Problem 5: Packet Latency Vandermonde Interpolation &amp; Extrapolation"),
        ("2", "Assignment 1, Problem 6: Satellite-to-Ground Wireless Energy Transfer (WET) Quadrature"),
        ("3", "Assignment 2, Problem 5: Two-Path M/M/1 Network Delay Convexity &amp; Newton Optimization"),
        ("4", "Assignment 2, Problem 6: Multi-Layer Regression &amp; Gradient Optimization on MNIST"),
    ]
    add_contents_table(story, sb, toc_rows)

    block_idx = [1]
    append_a1_problem5(story, sb, 1, block_idx)
    append_a1_problem6(story, sb, 2, block_idx)
    append_a2_problem5(story, sb, 3, block_idx)
    append_a2_problem6(story, sb, 4, block_idx)

    doc.build(story, canvasmaker=make_footer_canvas("MATH502 Problems 5 & 6 (A1 & A2) - Concepts and code explained"))
    print(f"Built PDF 2: {out_path}")


if __name__ == "__main__":
    build_pdf_1_assignment2_full()
    build_pdf_2_problems_5_and_6()
