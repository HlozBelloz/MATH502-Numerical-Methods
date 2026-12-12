# MATH502: Numerical Methods Coursework

**German University in Cairo (GUC)**  
**Faculty of Information Engineering and Technology (IET)**  
**Course:** MATH502 - Numerical Methods / Scientific Computing  
**Instructor:** Dr. Mohammad Shehab  
**Teaching Assistant:** Eng. Bahaaeldin Ibrahim (`bahaaeldin.ibrahim@guc.edu.eg`)  
**Students:** Mazen Altelbany (64-12371, Tutorial: T-04) & Yahia Talaat (64-3581, Tutorial: T-02)

---

## Repository Structure

```
MATH502-Numerical-Methods/
├── MATH502_Assignment1_Submission/            # Assignment 1 official submission package
│   └── ...                                    # Report PDF, run_all.m, Problems 1-6 (.m), README.md
├── MATH502_Assignment2_Submission/            # Assignment 2 official submission package (9 files)
│   ├── MATH502_Assignment2_Report.pdf         # 10-page formal report (Problems 1-6)
│   ├── run_all.m                              # Master MATLAB runner for Problems 1-5
│   ├── Problem1_Spectrum_Derivatives.m        # O(h^2) forward & centered differences
│   ├── Problem2_Surface_Shape_LSE.m           # Gauss, LU, Cholesky impossibility, Jacobi/GS divergence
│   ├── Problem3_Rectifier_Capacitor_ODE.m     # Euler & RK2 (Heun, Midpoint, Ralston)
│   ├── Problem4_Singular_IVP_RK4.m            # Classical RK4 on singular IVP (h = 2^-7)
│   ├── Problem5_Network_Delay_Optimization.m  # Symbolic Hessian, convexity & Newton optimization
│   ├── Problem6_MNIST_MLP_Regression.py       # (Bonus) First-principles NumPy MLP + Ridge + PyTorch parity
│   └── README.md                              # Package instructions & policy
├── assignment 1/                              # Assignment 1 source sheet, scripts, figures & companion PDFs
├── assignment 2/                              # Assignment 2 source sheets, LaTeX, figures, JSON & companion PDFs
│   ├── MATH502_Assignment2_Report_Final.pdf
│   ├── MATH502_Assignment2_Solutions_and_Code_Guide.pdf
│   ├── MATH502_Assignment2_Line_by_Line_Code_Explanation.pdf
│   ├── Hand_Analysis_Assignment2.tex
│   ├── problem6_results.json
│   └── requirements.txt
└── README.md                                  # Repository overview and documentation
```

---

## Assignment 1 Problems & Key Results Summary

All numerical methods are implemented **from first principles** using `for` loops, `while` loops, and `if` conditions without any built-in black-box solvers.

| Problem | Method / Topic | Custom Algorithmic Details | Key Results |
| :--- | :--- | :--- | :--- |
| **Problem 1: LORAN Positioning** | 2D Newton-Raphson Non-linear System | Evaluates 2D residuals & Jacobian, solves 2x2 system via custom Cramer's rule / Gaussian elimination (no `\`, no `fsolve`). | Converges in 4 iterations to x* = [254.2211, 219.3070]^T from x_0 = [200, 200]^T (residual < 1e-14). |
| **Problem 2: WSN RSSI Interpolation** | Newton Divided Differences & Horner Scheme | Builds divided differences via nested loops, evaluates at 5m via Horner backward loop, and expands to monomial standard form via synthetic polynomial multiplication loops (no `polyfit`, no `polyval`). | P_4(5) = -57.4545 dBm. 0.45 dB discrepancy with -57.0 dBm analyzed (multipath fading, shadowing). Horner uses 4 mults + 8 adds/subs. |
| **Problem 3: Diode DC Circuit** | Bisection & Secant Root-Finding | Solves Shockley KVL equation using custom `while` loops and interval-updating `if` conditions (no `fzero`). | Solved on [0, 5 mA] for tolerance 1e-4 A. Bisection requires 5 iters (0.2344 mA); Secant requires 3 iters (0.2530 mA). Root I* = 0.250181 mA. |
| **Problem 4: Diode Newton-Raphson** | 1D Newton-Raphson Method | Evaluates f(I) and f'(I) analytically, updates step size delta = -f/f' inside a `while` loop with convergence checks. | Converges in only 2 iterations for both I_0 = 0.35 mA and I_0 = 1.0 mA to I* = 0.2502 mA (V_D = 0.7498 V). Quadratic convergence confirmed. |
| **Problem 5: Packet Latency** | Vandermonde Interpolation & Runge Analysis | Constructs Vandermonde matrix via nested `for` loops, solves linear system using **Gaussian Elimination with Partial Pivoting** (`for` loops and `if` conditions), and evaluates via custom Horner loop (no `vander`, no `\`, no `polyval`). | Degree-6 polynomial from 7 points. cond(V) = 2.26 x 10^19. Model predicts -47.85 ms at 3 KB (extrapolation trap & Runge divergence). |
| **Problem 6: Satellite WET** | Analytical Closed Form & Numerical Quadrature | Implements Multiple Trapezoidal via accumulation loop, Simpson's 1/3 via loop with odd/even conditionals, and Monte-Carlo via sampling loop (no `trapz`, `integral`, or `mean`). | Closed-form derived via Weierstrass substitution u = tan(omega*t / 2) with symmetric 2x transit window. Evaluated for N = 4:4:32 satellites. Simpson 1/3 error ~ 10^-8 %, Trapezoidal error ~ 10^-4 %, Monte-Carlo error ~ 0.2 - 2.8 %. |

---

## How to Run the MATLAB Scripts

In MATLAB, change directory to `MATH502_Assignment1_Submission`:

```matlab
cd MATH502_Assignment1_Submission

% Run all problems sequentially:
run_all

% Or run individual scripts:
Problem1_LORAN
Problem2_RSSI
Problem3_Diode_Bisection_Secant
Problem4_Diode_Newton
Problem5_Packet_Latency
Problem6_Satellite_Energy_Harvesting
```

---

## Implementation Policy & Language Justification
In accordance with course and TA guidelines, **MATLAB (MathWorks R2026a)** was chosen with a strict first-principles implementation policy:
1. **Full Transparency:** Every numerical step (forward elimination, back substitution, divided differences, Horner evaluation, bracket reduction, Secant interpolation, Newton update, and composite quadrature) is written explicitly using `for` loops, `while` loops, and `if` conditions.
2. **Zero Black-Box Solvers:** Built-in numerical solvers such as `fsolve`, `fzero`, `vander`, `polyfit`, `polyval`, `trapz`, or matrix backslash `\` are not used for any problem solution.
3. **High-Precision IEEE 754 Arithmetic:** Native double-precision floating-point arithmetic enables accurate tracking of algorithm convergence and conditioning.

---

## Formal Reports & Assignment 2 Summary

### Assignment 1 Companion Files (inside `assignment 1/`)
- **Official Submission:** `MATH502_Assignment1_Submission/MATH502_Assignment1_Report.pdf`
- **Companion Guides:** `assignment 1/MATH502_Assignment1_Solutions_and_Code_Guide.pdf`

### Assignment 2 Problems 1--6 (Submission Package: `MATH502_Assignment2_Submission/`)
- **Problem 1:** Analytical derivatives (`f'(0.5) = 4.1553133469`, `f''(0.5) = -9.3219414231`) & `O(h^2)` forward (`4.1255273373`) vs. centered (`4.1749256779`) finite differences.
- **Problem 2:** Photometric stereo LSE via Gauss & Doolittle LU (`[0.1091, 4.2328, -254.5857]^T`), Cholesky impossibility (`A != A^T`, `a_33 < 0`), and Jacobi (`rho = 1.4143`) / Gauss-Seidel (`rho = 2.0002`) divergence.
- **Problem 3:** 150 uF rectifier capacitor ODE via Euler (`53.3067 V`), Heun (`26.6400 V`), Midpoint (`-0.0267 V`), and Ralston RK2 (`17.7511 V`, closest to `15.9741 V`).
- **Problem 4:** Classical RK4 on `x' = x/t + t*sec(x/t)` (`h = 2^-7`), reaching `1.519125` vs. exact `pi/2 = 1.570796`.
- **Problem 5:** Two-path M/M/1 network delay strict convexity & 5-step quadratic Newton convergence to `x* = (4.05765645, 0.94234355) Mbps`, `F* = 0.38625193`.
- **Problem 6 (Bonus):** Pure NumPy MLP MSE regression on `mnist_784` (`split before /255`):
  - Exp 1 (5k): Mini-Batch SGD (`B=64`, `92.68%`) vs. Full-Batch GD (`61.55%`)
  - Exp 2: One-Hot 10D (`95.61%`) vs. Scalar 1D (`58.85%`)
  - Exp 3 & 4: Depth `[784,128,64,10]` ReLU (`96.68%`), LR `2.00` divergence (`NaN`), Weight Decay `1e-4` (`96.38%`, `||W||_F = 16.16`)
  - Exp 5 (Bonus Parity) & Held-Out 10k Test: NumPy Vanilla SGD matches PyTorch Autograd (`95.98%` vs. `95.97%`, Val MSE `0.01049`); Closed-Form Ridge scores `86.16%` test in `0.584 s`; NumPy Momentum (`0.9`) + Cosine LR reaches **`97.76%` held-out test accuracy** (MSE `0.00513`).

- [**`MATH502_Assignment2_Report.pdf`**](MATH502_Assignment2_Submission/MATH502_Assignment2_Report.pdf) (Official 10-page submission report)
- [**`MATH502_Assignment2_Solutions_and_Code_Guide.pdf`**](assignment%202/MATH502_Assignment2_Solutions_and_Code_Guide.pdf) (Comprehensive solutions & code guide)
- [**`MATH502_Assignment2_Line_by_Line_Code_Explanation.pdf`**](assignment%202/MATH502_Assignment2_Line_by_Line_Code_Explanation.pdf) (Block-by-block & line-by-line oral prep guide)
