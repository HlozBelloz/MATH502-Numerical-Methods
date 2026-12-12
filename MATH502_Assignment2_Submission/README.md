# MATH502: Numerical Methods - Assignment 2 Submission Package
**German University in Cairo (GUC)**  
**Faculty of Information Engineering and Technology (IET)**  
**Course:** MATH502 - Numerical Methods / Scientific Computing  
**Instructor:** Dr. Mohammad Shehab  
**Teaching Assistant:** Eng. Bahaaeldin Ibrahim (`bahaaeldin.ibrahim@guc.edu.eg`)  
**Deadline:** December 15, 2026  

---

## Student Details
- **Student 1 Name:** Mazen Altelbany
- **Student 1 ID:** 64-12371 (Faculty of IET, GUC, Tutorial: T-04)
- **Student 2 Name:** Yahia Talaat
- **Student 2 ID:** 64-3581 (Faculty of IET, GUC, Tutorial: T-02)

---

## Package Contents

All MATLAB algorithms (Problems 1--5) are implemented **100% from first principles** using explicit control structures (`for` loops, `while` loops, and `if` conditions). No built-in numerical solvers, toolboxes, or black-box library routines (such as `diff`, `gradient`, matrix backslash `\`, `lu`, `chol`, `inv`, `eig`, `ode45`, `ode23`, or `fmincon`) are used for Problems 1--5. Problem 6 is implemented from first principles in Python using classical NumPy (`forward`, `backward`, L2 `step`, Momentum + Cosine Annealing LR) and cross-verified against PyTorch autograd and closed-form Ridge normal equations.

| File Name | Description |
| :--- | :--- |
| **`MATH502_Assignment2_Report.pdf`** | Formal 10-page student report with cover page, language justification, analytical derivations, manual calculations, result tables, and high-resolution plots across Problems 1--6. |
| **`run_all.m`** | Master MATLAB script that executes Problems 1 through 5 sequentially and displays all diagnostic plots. |
| **`Problem1_Spectrum_Derivatives.m`** | Analytical first and second derivatives of `f(x) = ln(50*x^2 + 3*sin(x) - exp(cos(x)) + pi^(2*x))`, plus custom `O(h^2)` forward and centered finite-difference stencils (`h = 0.05`). |
| **`Problem2_Surface_Shape_LSE.m`** | Solves the 3x3 photometric stereo LSE via custom Gauss Elimination and Doolittle `LU` factorization, proves why Cholesky (`LL^T`) is impossible, and demonstrates Jacobi & Gauss-Seidel divergence (`rho > 1`). |
| **`Problem3_Rectifier_Capacitor_ODE.m`** | Solves the 150 uF full-wave rectifier capacitor ODE at `t = 0.00004 s` (`h = 0.00002 s`) using explicit Euler and all three RK2 methods (Heun, Midpoint, Ralston) from scratch. |
| **`Problem4_Singular_IVP_RK4.m`** | Solves `x' = x/t + t*sec(x/t)` (`x(0) = 0`, `f(0,0) = 0`) on `[0, 1]` with `h = 2^(-7)` via a custom 128-step classical RK4 loop and compares against `x(t) = t*arcsin(t)`. |
| **`Problem5_Network_Delay_Optimization.m`** | Evaluates the symbolic Hessian of the two-path M/M/1 network delay function, verifies strict positive definiteness and convexity, and computes optimal link loads (`H = 5 Mbps`) via Newton's method. |
| **`Problem6_MNIST_MLP_Regression.py`** | **(Bonus)** First-principles NumPy MLP regression on `mnist_784` (strict split before `/255` scaling): Mini-Batch SGD vs. Full-Batch GD, One-Hot (95.61%) vs. Scalar (58.85%), Depth & ReLU/Tanh & LR sweeps, L2 Weight Decay sweep, PyTorch autograd parity (95.98% vs. 95.97%, MSE 0.01049 vs. 0.01049), Closed-Form Ridge normal equations (86.16% test), and Momentum + Cosine LR (**97.76%** test accuracy, MSE **0.00513** on untouched 10k test images). |
| **`README.md`** | Package overview and execution instructions. |

---

## How to Run the MATLAB Scripts

### Option 1: Run All Problems via Master Script
In MATLAB, navigate to this directory and run:
```matlab
run_all
```

### Option 2: Run Individual Problem Scripts
```matlab
Problem1_Spectrum_Derivatives
Problem2_Surface_Shape_LSE
Problem3_Rectifier_Capacitor_ODE
Problem4_Singular_IVP_RK4
Problem5_Network_Delay_Optimization
```

---

## How to Run Problem 6 (Python)

From the repository root with the virtual environment activated (or any Python environment having `numpy`, `scikit-learn`, `matplotlib`, and optional `torch` installed from `assignment 2/requirements.txt`):

```powershell
.\.venv\Scripts\python.exe .\MATH502_Assignment2_Submission\Problem6_MNIST_MLP_Regression.py
```

By default, running from inside `MATH502_Assignment2_Submission/` avoids cluttering the submission folder; pass `--save-artifacts` when reproducing the figures and `problem6_results.json` inside `assignment 2/`.
