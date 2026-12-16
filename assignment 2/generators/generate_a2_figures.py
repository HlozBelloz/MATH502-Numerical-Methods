import os
import math
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("figures", exist_ok=True)

# Clean academic aesthetic matching Assignment 1 figures
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 10.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 1.2,
    "grid.color": "#cbd5e1",
    "grid.linestyle": "-",
    "grid.linewidth": 0.7,
    "grid.alpha": 0.75,
    "legend.frameon": True,
    "legend.edgecolor": "#cbd5e1",
    "legend.fontsize": 9.2,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

C_BLUE   = "#2563eb"
C_RED    = "#dc2626"
C_GREEN  = "#10b981"
C_AMBER  = "#f59e0b"
C_PURPLE = "#7c3aed"
C_NAVY   = "#1e3a8a"
C_DARK   = "#0f172a"

# =============================================================================
# FIGURE 1: Problem 1 - Spectrum Envelope & O(h^2) Finite Differences
# =============================================================================
ln_pi = math.log(math.pi)
def g_fn(x):
    return 50.0 * x**2 + 3.0 * np.sin(x) - np.exp(np.cos(x)) + np.pi**(2.0 * x)
def gp_fn(x):
    return 100.0 * x + 3.0 * np.cos(x) + np.sin(x) * np.exp(np.cos(x)) + 2.0 * ln_pi * (np.pi**(2.0 * x))
def gpp_fn(x):
    return 100.0 - 3.0 * np.sin(x) + (np.cos(x) - np.sin(x)**2) * np.exp(np.cos(x)) + 4.0 * (ln_pi**2) * (np.pi**(2.0 * x))
def f_fn(x):
    return np.log(g_fn(x))
def fp_fn(x):
    return gp_fn(x) / g_fn(x)

x_dense = np.linspace(0.16, 1.0, 400)
h1 = 0.05
x_nodes = np.linspace(0.20, 1.0, 17)
fp_fwd_nodes = (-f_fn(x_nodes + 2*h1) + 4*f_fn(x_nodes + h1) - 3*f_fn(x_nodes)) / (2*h1)
fp_cen_nodes = (f_fn(x_nodes + h1) - f_fn(x_nodes - h1)) / (2*h1)
fp_ex_nodes  = fp_fn(x_nodes)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
ax1.plot(x_dense, f_fn(x_dense), color=C_NAVY, lw=2.2, label="Envelope f(x)")
ax1.plot(x_dense, fp_fn(x_dense), color=C_BLUE, lw=2.2, label="Analytical f'(x)")
ax1.plot(x_nodes, fp_fwd_nodes, "o--", color=C_RED, lw=1.4, ms=4.5, label="Forward Diff O(h^2)")
ax1.plot(x_nodes, fp_cen_nodes, "s:", color=C_GREEN, lw=1.6, ms=4.5, label="Centered Diff O(h^2)")
ax1.plot(0.5, fp_fn(0.5), "*", color=C_PURPLE, ms=13, zorder=6, label="f'(0.5) = 4.1553")
ax1.annotate("x = 0.5\nf'(0.5) = 4.1553", xy=(0.5, fp_fn(0.5)), xytext=(0.58, 4.85),
             fontsize=9, fontweight="bold", color=C_PURPLE,
             arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.3))
ax1.set_title("Spectrum Envelope & First Derivative")
ax1.set_xlabel("Normalized Frequency x")
ax1.set_ylabel("Function / Derivative Value")
ax1.grid(True)
ax1.legend(loc="upper right")

err_fwd = np.abs(fp_ex_nodes - fp_fwd_nodes)
err_cen = np.abs(fp_ex_nodes - fp_cen_nodes)
ax2.semilogy(x_nodes, err_fwd, "o-", color=C_RED, lw=1.8, ms=5, label="Forward O(h^2) |Error|")
ax2.semilogy(x_nodes, err_cen, "s-", color=C_GREEN, lw=1.8, ms=5, label="Centered O(h^2) |Error|")
ax2.axvline(0.5, color=C_PURPLE, ls="--", lw=1.2, alpha=0.8)
ax2.plot(0.5, abs(fp_fn(0.5) - (-f_fn(0.6)+4*f_fn(0.55)-3*f_fn(0.5))/0.1), "o", color=C_RED, ms=8)
ax2.plot(0.5, abs(fp_fn(0.5) - (f_fn(0.55)-f_fn(0.45))/0.1), "s", color=C_GREEN, ms=8)
ax2.annotate("Fwd Err = 2.98e-2\nCen Err = 1.96e-2", xy=(0.5, 0.024), xytext=(0.56, 0.12),
             fontsize=9, fontweight="bold", color=C_DARK,
             arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.2))
ax2.set_title("Pointwise Absolute Truncation Errors (h = 0.05)")
ax2.set_xlabel("Normalized Frequency x")
ax2.set_ylabel("Absolute Error |f'_{exact}(x) - f'_{num}(x)|")
ax2.grid(True, which="both", alpha=0.5)
ax2.legend(loc="upper right")

plt.tight_layout()
plt.savefig("figures/fig_a2_problem1.png", dpi=300)
plt.close()

# =============================================================================
# FIGURE 2: Problem 2 - Photometric Stereo LSE Direct vs Iterative Divergence
# =============================================================================
A2 = np.array([[0.2425, 0.0, -0.9701],
               [0.0, 0.2425, -0.9701],
               [-0.2357, -0.2357, -0.9428]])
b2 = np.array([247.0, 248.0, 239.0])
x_exact2 = np.array([0.1090524582, 4.2327637984, -254.5856661982])

K_iter = 16
xj = np.zeros(3)
xgs = np.zeros(3)
err_j = [np.max(np.abs(xj - x_exact2))]
err_gs = [np.max(np.abs(xgs - x_exact2))]
for k in range(1, K_iter + 1):
    xj_new = np.zeros(3)
    for i in range(3):
        xj_new[i] = (b2[i] - sum(A2[i, j]*xj[j] for j in range(3) if j != i)) / A2[i, i]
    xj = xj_new
    err_j.append(np.max(np.abs(xj - x_exact2)))

    for i in range(3):
        xgs[i] = (b2[i] - sum(A2[i, j]*xgs[j] for j in range(3) if j != i)) / A2[i, i]
    err_gs.append(np.max(np.abs(xgs - x_exact2)))

k_arr = np.arange(0, K_iter + 1)
rho_J = math.sqrt(2.0 * (0.9701 / 0.2425) * (0.2357 / 0.9428))
rho_GS = 2.0 * (0.9701 / 0.2425) * (0.2357 / 0.9428)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
ax1.semilogy(k_arr, err_j, "o-", color=C_BLUE, lw=1.9, ms=5, label=f"Jacobi Error (rho = {rho_J:.4f} > 1)")
ax1.semilogy(k_arr, err_gs, "s-", color=C_RED, lw=1.9, ms=5, label=f"Gauss-Seidel Error (rho = {rho_GS:.4f} > 1)")
ax1.semilogy(k_arr, err_j[0] * (rho_J**k_arr), "--", color=C_BLUE, lw=1.1, alpha=0.7, label="Asymptotic 1.4143^k")
ax1.semilogy(k_arr, err_gs[0] * (rho_GS**k_arr), "--", color=C_RED, lw=1.1, alpha=0.7, label="Asymptotic 2.0002^k")
ax1.set_title("Problem 2: Jacobi & Gauss-Seidel Divergence")
ax1.set_xlabel("Iteration Number k")
ax1.set_ylabel("Infinity-Norm Error ||x^{(k)} - x^*||_inf")
ax1.grid(True, which="both", alpha=0.5)
ax1.legend(loc="upper left")

labels = ["x_1", "x_2", "x_3"]
xpos = np.arange(len(labels))
w = 0.34
ax2.bar(xpos - w/2, x_exact2, width=w, color=C_NAVY, label="Gauss Elimination")
ax2.bar(xpos + w/2, x_exact2, width=w, color=C_GREEN, label="Doolittle LU Factorization")
for idx, val in enumerate(x_exact2):
    va = "bottom" if val >= 0 else "top"
    offset = 6 if val >= 0 else -14
    ax2.text(idx, val + offset, f"{val:.2f}", ha="center", va=va, fontsize=9.5, fontweight="bold", color=C_DARK)
ax2.axhline(0, color="#64748b", lw=0.9)
ax2.set_ylim(-295, 45)
ax2.set_xticks(xpos)
ax2.set_xticklabels(labels)
ax2.set_title("Consistent Direct Solution (Gauss & LU)")
ax2.set_ylabel("Incident Intensity Component Value")
ax2.grid(True, axis="y")
ax2.legend(loc="lower left")

plt.tight_layout()
plt.savefig("figures/fig_a2_problem2.png", dpi=300)
plt.close()

# =============================================================================
# FIGURE 3: Problem 3 - Rectifier Capacitor ODE (Euler & RK2 Variants)
# =============================================================================
C_cap = 150e-6
def dvdt3(t, v):
    diode = (abs(18.0 * math.cos(120.0 * math.pi * t)) - 2.0 - v) / 0.04
    return (1.0 / C_cap) * (-0.1 + max(diode, 0.0))

# High-res reference trajectory
t_ref = np.linspace(0.0, 0.00004, 4001)
h_ref = t_ref[1] - t_ref[0]
v_ref = np.zeros_like(t_ref)
for i in range(len(t_ref) - 1):
    ti, vi = t_ref[i], v_ref[i]
    k1 = dvdt3(ti, vi)
    k2 = dvdt3(ti + 0.5*h_ref, vi + 0.5*h_ref*k1)
    k3 = dvdt3(ti + 0.5*h_ref, vi + 0.5*h_ref*k2)
    k4 = dvdt3(ti + h_ref, vi + h_ref*k3)
    v_ref[i+1] = vi + (h_ref/6.0)*(k1 + 2*k2 + 2*k3 + k4)

t_s = np.array([0.0, 0.00002, 0.00004])
v_euler   = np.array([0.0, 53.32000000, 53.30666667])
v_heun    = np.array([0.0, 26.65333333, 26.64000000])
v_mid     = np.array([0.0, -0.01333333, -0.02666667])
v_ralston = np.array([0.0, 17.76444444, 17.75111111])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
ax1.plot(t_ref * 1e6, v_ref, color=C_DARK, lw=2.4, label="Exact Reference (tau = 6 us)")
ax1.plot(t_s * 1e6, v_euler, "o--", color=C_RED, lw=1.8, ms=6.5, label="Euler (53.31 V)")
ax1.plot(t_s * 1e6, v_heun, "s--", color=C_BLUE, lw=1.8, ms=6.5, label="RK2 Heun (26.64 V)")
ax1.plot(t_s * 1e6, v_ralston, "^-", color=C_GREEN, lw=2.0, ms=7.0, label="RK2 Ralston (17.75 V)")
ax1.plot(t_s * 1e6, v_mid, "d:", color=C_PURPLE, lw=1.8, ms=6.5, label="RK2 Midpoint (-0.03 V)")
ax1.set_title("Rectifier Capacitor Voltage (h = 20 us)")
ax1.set_xlabel("Time t [us]")
ax1.set_ylabel("Capacitor Voltage v(t) [V]")
ax1.grid(True)
ax1.legend(loc="upper left", fontsize=8.8)

m_names = ["Exact\nRef", "Euler", "RK2\nHeun", "RK2\nMidpoint", "RK2\nRalston"]
m_vals  = [v_ref[-1], v_euler[-1], v_heun[-1], v_mid[-1], v_ralston[-1]]
m_cols  = [C_DARK, C_RED, C_BLUE, C_PURPLE, C_GREEN]
bars = ax2.bar(m_names, m_vals, color=m_cols, width=0.55)
for bar, val in zip(bars, m_vals):
    va = "bottom" if val >= 0 else "top"
    y_pos = val + (1.0 if val >= 0 else -2.8)
    ax2.text(bar.get_x() + bar.get_width()/2.0, y_pos, f"{val:.2f} V",
             ha="center", va=va, fontsize=9, fontweight="bold", color=C_DARK)
ax2.axhline(v_ref[-1], color=C_DARK, ls="--", lw=1.1, alpha=0.65)
ax2.set_ylim(-6.5, 60.0)
ax2.set_title("Voltage Comparison at t = 0.00004 s")
ax2.set_ylabel("Capacitor Voltage v(0.00004) [V]")
ax2.grid(True, axis="y")

plt.tight_layout()
plt.savefig("figures/fig_a2_problem3.png", dpi=300)
plt.close()

# =============================================================================
# FIGURE 4: Problem 4 - Classical RK4 vs Exact Solution x(t) = t arcsin(t)
# =============================================================================
def f4(t, x):
    if t == 0.0 and x == 0.0:
        return 0.0
    return x / t + t / math.cos(x / t)

h4 = 2.0**(-7)
N4 = 128
t4 = np.zeros(N4 + 1)
x4 = np.zeros(N4 + 1)
for i in range(N4):
    ti, xi = t4[i], x4[i]
    k1 = f4(ti, xi)
    k2 = f4(ti + 0.5*h4, xi + 0.5*h4*k1)
    k3 = f4(ti + 0.5*h4, xi + 0.5*h4*k2)
    k4 = f4(ti + h4, xi + h4*k3)
    x4[i+1] = xi + (h4/6.0)*(k1 + 2*k2 + 2*k3 + k4)
    t4[i+1] = ti + h4

x4_exact = t4 * np.arcsin(t4)
err4 = np.abs(x4_exact - x4)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
ax1.plot(t4, x4_exact, color=C_NAVY, lw=2.4, label="Exact x(t) = t arcsin(t)")
ax1.plot(t4, x4, "--", color=C_RED, lw=1.8, label="Classical RK4 (h = 2^{-7})")
ax1.plot(t4[::8], x4[::8], "o", color=C_GREEN, ms=5, label="RK4 Sampled Steps")
ax1.annotate("Endpoint Singularity (t = 1)\nExact = 1.5708, RK4 = 1.5191",
             xy=(1.0, x4[-1]), xytext=(0.43, 1.33),
             fontsize=9, fontweight="bold", color=C_RED,
             arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.3))
ax1.set_title("Problem 4: RK4 vs Exact Trajectory on [0, 1]")
ax1.set_xlabel("Time t")
ax1.set_ylabel("Solution x(t)")
ax1.grid(True)
ax1.legend(loc="upper left")

ax2.semilogy(t4[1:], err4[1:], "-", color=C_PURPLE, lw=2.0, label="|x_{exact}(t) - x_{RK4}(t)|")
ax2.plot(t4[1], err4[1], "o", color=C_AMBER, ms=7, label=f"Step 1 (h^2/6 = {err4[1]:.2e})")
ax2.plot(t4[-1], err4[-1], "s", color=C_RED, ms=7, label=f"Step 128 (Err = {err4[-1]:.2e})")
ax2.set_title("Pointwise RK4 Absolute Error Profile")
ax2.set_xlabel("Time t")
ax2.set_ylabel("Absolute Error |x_{exact}(t) - x_{RK4}(t)|")
ax2.grid(True, which="both", alpha=0.5)
ax2.legend(loc="upper left")

plt.tight_layout()
plt.savefig("figures/fig_a2_problem4.png", dpi=300)
plt.close()

# =============================================================================
# FIGURE 5: Problem 5 - Two-Path M/M/1 Network Delay Convexity & Newton Method
# =============================================================================
c1, c2, Dp, H = 7.0, 3.0, 0.1, 5.0
def F5(x1, x2):
    return (1.0 / H) * (x1 / (c1 - x1) + x2 / (c2 - x2) + x2 * Dp)

x1_curve = np.linspace(2.12, 4.96, 300)
F_curve  = F5(x1_curve, H - x1_curve)

# Newton trajectory
x1_iter = [3.5]
grad_iter = []
for _ in range(6):
    xk = x1_iter[-1]
    x2k = H - xk
    g_red = c1/(H*(c1 - xk)**2) - (c2/(H*(c2 - x2k)**2) + Dp/H)
    h_red = 2*c1/(H*(c1 - xk)**3) + 2*c2/(H*(c2 - x2k)**3)
    grad_iter.append(abs(g_red))
    dx = -g_red / h_red
    if abs(dx) < 1e-14:
        break
    x1_iter.append(xk + dx)

x1_iter = np.array(x1_iter)
F_iter  = F5(x1_iter, H - x1_iter)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
ax1.plot(x1_curve, F_curve, color=C_BLUE, lw=2.3, label="Constrained Network Delay F(x_{1,1}, 5 - x_{1,1})")
ax1.plot(x1_iter, F_iter, "o--", color=C_GREEN, lw=1.6, ms=6.5, label="Newton Iterates (x_0 = 3.5 Mbps)")
ax1.plot(x1_iter[-1], F_iter[-1], "*", color=C_PURPLE, ms=14, zorder=6,
         label=f"Optimum ({x1_iter[-1]:.4f}, {5-x1_iter[-1]:.4f}) Mbps")
ax1.annotate(f"Global Minimum\nx* = (4.0577, 0.9423) Mbps\nF* = {F_iter[-1]:.4f}",
             xy=(x1_iter[-1], F_iter[-1]), xytext=(2.85, 0.92),
             fontsize=9, fontweight="bold", color=C_PURPLE,
             arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.3))
ax1.set_title("M/M/1 Convex Network Delay & Newton Path")
ax1.set_xlabel("Link 1 Load x_{1,1} [Mbps]  (Link 2: x_{1,2} = 5 - x_{1,1})")
ax1.set_ylabel("Network Delay F [s/packet]")
ax1.grid(True)
ax1.legend(loc="upper left", fontsize=8.7)

k_n = np.arange(len(grad_iter))
ax2.semilogy(k_n, np.maximum(grad_iter, 1e-17), "s-", color=C_RED, lw=2.0, ms=6.5,
             label="KKT Gradient Residual |phi'(x_{1,1}^{(k)})|")
ax2.set_xticks(k_n)
ax2.set_title("Quadratic Convergence of Newton's Method")
ax2.set_xlabel("Iteration Number k")
ax2.set_ylabel("Optimality Residual |dF/dx_{1,1} - dF/dx_{1,2}|")
ax2.grid(True, which="both", alpha=0.5)
ax2.legend(loc="upper right")

plt.tight_layout()
plt.savefig("figures/fig_a2_problem5.png", dpi=300)
plt.close()

print("All 5 Assignment 2 figures generated successfully in figures/!")
