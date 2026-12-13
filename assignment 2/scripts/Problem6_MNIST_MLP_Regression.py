"""
MATH502: Numerical Analysis and Discrete Mathematics - Assignment 2
Problem 6: Multi-Layer Regression & Gradient Optimization on MNIST Dataset
Students: Mazen Altelbany (64-12371, T-04) & Yahia Talaat (64-3581, T-02)
German University in Cairo (GUC)

Implements:
  - First-principles NumPy Multi-Layer Perceptron (MLP) trained with MSE regression
  - Experiment 1: Mini-Batch SGD (B=64) vs Full-Batch GD (B=5000) on 5,000 subset
  - Experiment 2: Formulation A (10D One-Hot MSE) vs Formulation B (1D Scalar MSE)
  - Experiment 3: Depth (0, 1, 2 hidden layers), ReLU vs Tanh, and LR sweep
  - Experiment 4: L2 Regularization / Weight Decay sweep
  - Experiment 5 (Bonus): Pure NumPy vs PyTorch Autograd parity, Closed-Form Ridge
    Normal Equations for [784, 10], and SGD + Momentum + Cosine Annealing LR
  - Final evaluation (evaluated ONCE) on the 10,000 held-out MNIST test images
"""

import argparse
import json
import math
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.model_selection import StratifiedShuffleSplit

try:
    import torch
    import torch.nn as nn
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False


# =============================================================================
# 1. Path & Artifact Configuration
# =============================================================================
def resolve_paths(force_save: bool = False):
    script_dir = Path(__file__).resolve().parent
    parent_dir = script_dir.parent
    if (parent_dir / "assignment 2").is_dir():
        a2_dir = parent_dir / "assignment 2"
    elif script_dir.name == "scripts" and (parent_dir / "figures").is_dir():
        a2_dir = parent_dir
    else:
        a2_dir = None

    save_artifacts = force_save or (a2_dir is not None)
    base = a2_dir or script_dir
    return save_artifacts, base / "data_cache", base / "figures", base / "problem6_results.json"


# =============================================================================
# 2. Dataset Loading, Integrity Verification, Splitting & Scaling
# =============================================================================
def load_mnist_data(cache_dir: Path | None = None, seed: int = 42):
    cache_file = (cache_dir / "mnist_784.npz") if cache_dir is not None else None
    if cache_file is not None and cache_file.exists():
        npz = np.load(cache_file)
        X_raw, y_raw = npz["X"], npz["y"]
    else:
        print("Fetching mnist_784 via scikit-learn OpenML...")
        mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="liac-arff")
        X_raw, y_raw = mnist.data.astype(np.uint8), mnist.target.astype(np.int64)
        if cache_file is not None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(cache_file, X=X_raw, y=y_raw)

    # Data integrity assertions before any splitting/preprocessing
    assert X_raw.shape == (70000, 784) and y_raw.shape == (70000,), f"Unexpected shapes: {X_raw.shape}, {y_raw.shape}"
    assert not (np.isnan(X_raw).any() or np.isnan(y_raw).any()), "NaN detected in MNIST data"
    assert X_raw.min() >= 0 and X_raw.max() <= 255, "Pixel range out of [0, 255]"

    # Standard MNIST split FIRST (60,000 dev / 10,000 held-out test) before scaling
    X_dev_raw, y_dev = X_raw[:60000], y_raw[:60000]
    X_test_raw, y_test = X_raw[60000:], y_raw[60000:]

    # Stratified split of 60,000 -> 50,000 train + 10,000 validation
    tr_idx, va_idx = next(StratifiedShuffleSplit(n_splits=1, test_size=10000, random_state=seed).split(X_dev_raw, y_dev))
    X_train_raw, y_train = X_dev_raw[tr_idx], y_dev[tr_idx]
    X_val_raw, y_val = X_dev_raw[va_idx], y_dev[va_idx]

    # Stratified 5,000-image subset from 50,000 training images for Full-Batch vs SGD
    sub_idx, _ = next(StratifiedShuffleSplit(n_splits=1, train_size=5000, random_state=seed).split(X_train_raw, y_train))
    X_sub_raw, y_sub = X_train_raw[sub_idx], y_train[sub_idx]

    # Independent [0, 1] normalization per split
    # Formulation A (One-Hot 10D) and Formulation B (Scalar 1D) targets
    data = {}
    splits = [
        ("train", X_train_raw, y_train),
        ("val", X_val_raw, y_val),
        ("test", X_test_raw, y_test),
        ("sub", X_sub_raw, y_sub),
    ]
    for name, Xr, yr in splits:
        oh = np.zeros((yr.shape[0], 10), dtype=np.float32)
        oh[np.arange(yr.shape[0]), yr] = 1.0
        data[f"X_{name}"] = Xr.astype(np.float32) / 255.0
        data[f"y_{name}"] = yr
        data[f"Y_{name}_oh"] = oh
        if name != "sub":
            data[f"Y_{name}_sc"] = yr.astype(np.float32).reshape(-1, 1)
            data[f"class_counts_{name}"] = np.bincount(yr, minlength=10).tolist()
    return data


# =============================================================================
# 3. First-Principles NumPy Multi-Layer Perceptron (MSE Regression)
# =============================================================================
def predict_digits(Y_hat, formulation="onehot"):
    if formulation == "onehot":
        return np.argmax(Y_hat, axis=1)
    return np.clip(np.rint(Y_hat[:, 0]), 0, 9).astype(np.int64)


class NumPyMLP:
    """
    Feedforward neural network implemented from first principles in NumPy.
    Hidden layers use ReLU or Tanh activation; output layer is linear.
    Loss: L = (1 / (B * k)) * ||Y_hat - Y||_F^2 + (lambda / 2) * sum ||W^(l)||_F^2.
    """

    def __init__(self, layer_dims, activation="relu", seed=42):
        self.layer_dims = list(layer_dims)
        self.activation = activation.lower()
        self.num_layers = len(self.layer_dims) - 1
        rng = np.random.default_rng(seed)

        self.W, self.b, self.vW, self.vb = [], [], [], []
        for l in range(self.num_layers):
            d_in, d_out = self.layer_dims[l], self.layer_dims[l + 1]
            if l < self.num_layers - 1 and self.activation == "relu":
                scale = math.sqrt(2.0 / d_in)  # He initialization
            else:
                scale = math.sqrt(1.0 / d_in)  # Xavier / LeCun initialization

            W_l = (rng.standard_normal((d_in, d_out)) * scale).astype(np.float32)
            b_l = np.zeros((1, d_out), dtype=np.float32)
            self.W.append(W_l)
            self.b.append(b_l)
            self.vW.append(np.zeros_like(W_l))
            self.vb.append(np.zeros_like(b_l))

        self.cache_H, self.cache_Z = [], []
        self.dW = [None] * self.num_layers
        self.db = [None] * self.num_layers

    def _activate(self, Z):
        if self.activation == "relu":
            return np.maximum(0.0, Z)
        if self.activation == "tanh":
            return np.tanh(Z)
        raise ValueError(f"Unsupported activation: {self.activation}")

    def forward(self, X, store_cache=True):
        H = X
        if store_cache:
            self.cache_H, self.cache_Z = [H], []
        for l in range(self.num_layers):
            Z = H @ self.W[l] + self.b[l]
            H = self._activate(Z) if l < self.num_layers - 1 else Z  # Linear regression output layer
            if store_cache:
                self.cache_Z.append(Z)
                self.cache_H.append(H)
        return H

    def backward(self, Y):
        B, k = Y.shape
        # Derivative of (1 / (B*k)) * ||Y_hat - Y||_F^2 w.r.t. Y_hat
        delta = (2.0 / (B * k)) * (self.cache_H[-1] - Y)

        for l in range(self.num_layers - 1, -1, -1):
            self.dW[l] = self.cache_H[l].T @ delta
            self.db[l] = np.sum(delta, axis=0, keepdims=True)
            if l > 0:
                d_act = delta @ self.W[l].T
                delta = d_act * (self.cache_Z[l - 1] > 0.0 if self.activation == "relu" else 1.0 - self.cache_H[l] ** 2)

    def step(self, lr, weight_decay=0.0, momentum=0.0):
        for l in range(self.num_layers):
            gW = self.dW[l] + weight_decay * self.W[l]
            gb = self.db[l]  # Bias is not regularized
            if momentum > 0.0:
                self.vW[l] = momentum * self.vW[l] + gW
                self.vb[l] = momentum * self.vb[l] + gb
                gW, gb = self.vW[l], self.vb[l]
            self.W[l] -= lr * gW
            self.b[l] -= lr * gb

    def weight_frobenius_norm(self):
        return float(math.sqrt(sum(float(np.sum(w * w)) for w in self.W)))

    def predict_raw(self, X, chunk_size=2048):
        return np.vstack([self.forward(X[s : s + chunk_size], store_cache=False) for s in range(0, X.shape[0], chunk_size)])

    def evaluate(self, X, Y_target, y_digits, formulation="onehot"):
        Y_hat = self.predict_raw(X)
        preds = predict_digits(Y_hat, formulation)
        return float(np.mean((Y_hat - Y_target) ** 2)), float(np.mean(preds == y_digits)), preds, Y_hat


def train_numpy_mlp(
    X_train, Y_train, y_train_digits, X_val, Y_val, y_val_digits, layer_dims,
    activation="relu", batch_size=64, epochs=20, lr=0.2, weight_decay=0.0,
    momentum=0.0, cosine_lr=False, formulation="onehot", seed=42,
):
    model = NumPyMLP(layer_dims, activation=activation, seed=seed)
    rng, N = np.random.default_rng(seed + 100), X_train.shape[0]
    hist = {k: [] for k in ("train_mse", "val_mse", "train_acc", "val_acc")}
    total_steps, diverged, t_start = 0, False, time.perf_counter()

    for ep in range(epochs):
        lr_ep = 0.005 + 0.5 * (lr - 0.005) * (1.0 + math.cos(math.pi * ep / max(epochs, 1))) if cosine_lr else lr
        tr_sq_sum, tr_elems, tr_correct = 0.0, 0, 0
        if batch_size >= N:
            batches = [slice(None)]
        else:
            perm = rng.permutation(N)
            batches = [perm[s : s + batch_size] for s in range(0, N, batch_size)]

        with np.errstate(over="ignore", invalid="ignore"):
            for idx in batches:
                X_b, Y_b, y_b = X_train[idx], Y_train[idx], y_train_digits[idx]
                Y_hat_b = model.forward(X_b)
                if not np.isfinite(Y_hat_b).all() or (batch_size < N and float(np.mean((Y_hat_b - Y_b) ** 2)) > 1e6):
                    diverged = True
                    break
                tr_sq_sum += float(np.sum((Y_hat_b - Y_b) ** 2))
                tr_elems += Y_b.size
                tr_correct += int(np.sum(predict_digits(Y_hat_b, formulation) == y_b))
                model.backward(Y_b)
                model.step(lr_ep, weight_decay=weight_decay, momentum=momentum)
                total_steps += 1

        if diverged:
            tr_mse, va_mse, tr_acc, va_acc = float("nan"), float("nan"), 0.1, 0.1
        else:
            tr_mse, tr_acc = tr_sq_sum / max(tr_elems, 1), tr_correct / float(N)
            va_mse, va_acc, _, _ = model.evaluate(X_val, Y_val, y_val_digits, formulation)
            if not (math.isfinite(tr_mse) and math.isfinite(va_mse)) or tr_mse > 1e6:
                diverged, tr_mse, va_mse = True, float("nan"), float("nan")

        for k, v in zip(("train_mse", "val_mse", "train_acc", "val_acc"), (tr_mse, va_mse, tr_acc, va_acc)):
            hist[k].append(v)
        if diverged:
            break

    if not diverged:
        hist["train_mse"][-1], hist["train_acc"][-1], _, _ = model.evaluate(X_train, Y_train, y_train_digits, formulation)

    return model, {
        **hist,
        "final_train_mse": hist["train_mse"][-1], "final_val_mse": hist["val_mse"][-1],
        "final_train_acc": hist["train_acc"][-1], "final_val_acc": hist["val_acc"][-1],
        "best_val_acc": max(hist["val_acc"]),
        "weight_norm": model.weight_frobenius_norm() if not diverged else float("nan"),
        "total_steps": total_steps, "elapsed_s": time.perf_counter() - t_start, "diverged": diverged,
    }


# =============================================================================
# 4. Closed-Form Analytical Ridge Solver & PyTorch Parity Trainer (Bonus)
# =============================================================================
def solve_closed_form_ridge(X_train, Y_train_oh, X_val, Y_val_oh, y_val, weight_decay=1e-4):
    """Exact convex optimum of (1/(N*k))||X_aug*W - Y||_F^2 + (lambda/2)||W||_F^2."""
    t0 = time.perf_counter()
    N, k = Y_train_oh.shape
    X_aug = np.hstack([X_train.astype(np.float64), np.ones((N, 1), dtype=np.float64)])
    reg_diag = np.ones(X_aug.shape[1], dtype=np.float64)
    reg_diag[-1] = 0.0  # Bias term unpenalized

    W_aug = np.linalg.solve(X_aug.T @ X_aug + np.diag((N * k * weight_decay / 2.0) * reg_diag), X_aug.T @ Y_train_oh.astype(np.float64))
    W_lin, b_lin = W_aug[:-1, :], W_aug[-1:, :]
    Y_hat_val = X_val.astype(np.float64) @ W_lin + b_lin
    val_mse = float(np.mean((Y_hat_val - Y_val_oh) ** 2))
    val_acc = float(np.mean(np.argmax(Y_hat_val, axis=1) == y_val))
    return W_lin, b_lin, val_mse, val_acc, time.perf_counter() - t0


def train_pytorch_mlp_parity(
    X_train, Y_train, y_train_digits, X_val, Y_val, y_val_digits,
    layer_dims, batch_size=64, epochs=20, lr=0.2, weight_decay=1e-4, seed=42,
):
    if not HAS_TORCH:
        return None

    # Initialize from identical NumPy weights for exact algorithmic parity comparison
    np_ref = NumPyMLP(layer_dims, activation="relu", seed=seed)
    layers, weights_params, bias_params = [], [], []
    for l in range(len(layer_dims) - 1):
        lin = nn.Linear(layer_dims[l], layer_dims[l + 1])
        with torch.no_grad():
            lin.weight.copy_(torch.from_numpy(np_ref.W[l].T.copy()))
            lin.bias.copy_(torch.from_numpy(np_ref.b[l].reshape(-1).copy()))
        weights_params.append(lin.weight)
        bias_params.append(lin.bias)
        layers.append(lin)
        if l < len(layer_dims) - 2:
            layers.append(nn.ReLU())

    net = nn.Sequential(*layers)
    criterion = nn.MSELoss(reduction="mean")
    optimizer = torch.optim.SGD(
        [{"params": weights_params, "weight_decay": weight_decay}, {"params": bias_params, "weight_decay": 0.0}], lr=lr
    )
    X_tr_t, Y_tr_t, X_va_t, Y_va_t = map(torch.from_numpy, (X_train, Y_train, X_val, Y_val))
    rng, N = np.random.default_rng(seed + 100), X_train.shape[0]
    hist_val_mse, hist_val_acc, t_start = [], [], time.perf_counter()

    for _ in range(epochs):
        perm = rng.permutation(N)
        net.train()
        for start in range(0, N, batch_size):
            idx = perm[start : start + batch_size]
            optimizer.zero_grad()
            criterion(net(X_tr_t[idx]), Y_tr_t[idx]).backward()
            optimizer.step()

        net.eval()
        with torch.no_grad():
            va_out = net(X_va_t)
            hist_val_mse.append(float(criterion(va_out, Y_va_t).item()))
            hist_val_acc.append(float(np.mean(torch.argmax(va_out, dim=1).numpy() == y_val_digits)))

    return {
        "val_mse": hist_val_mse, "val_acc": hist_val_acc,
        "final_val_mse": hist_val_mse[-1], "final_val_acc": hist_val_acc[-1],
        "best_val_acc": max(hist_val_acc), "elapsed_s": time.perf_counter() - t_start,
    }


# =============================================================================
# 5. Confusion Matrix & Per-Class Metrics (First Principles)
# =============================================================================
def compute_confusion_and_f1(y_true, y_pred, num_classes=10):
    cm = np.zeros((num_classes, num_classes), dtype=np.int64)
    for t, p in zip(y_true, y_pred):
        cm[int(t), int(p)] += 1

    per_class = []
    for c in range(num_classes):
        tp, row_sum, col_sum = int(cm[c, c]), int(cm[c, :].sum()), int(cm[:, c].sum())
        prec = tp / col_sum if col_sum > 0 else 0.0
        rec = tp / row_sum if row_sum > 0 else 0.0
        f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        per_class.append({"digit": c, "precision": prec, "recall": rec, "f1": f1, "support": row_sum})
    return cm, per_class


# =============================================================================
# 6. High-Resolution Diagnostic Plotting
# =============================================================================
def generate_figures(results, cm_test, W_ridge, fig_dir: Path):
    fig_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 10,
        "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.labelsize": 10.5,
        "axes.edgecolor": "#cbd5e1", "axes.linewidth": 1.1, "grid.color": "#cbd5e1",
        "grid.linewidth": 0.65, "grid.alpha": 0.75, "legend.frameon": True,
        "legend.edgecolor": "#cbd5e1", "legend.fontsize": 8.6,
        "figure.facecolor": "white", "axes.facecolor": "white",
    })
    C_NAVY, C_BLUE, C_RED, C_GREEN, C_PURPLE, C_AMBER = "#1e3a8a", "#2563eb", "#dc2626", "#10b981", "#7c3aed", "#f59e0b"

    def style_ax(ax, title, xlabel="", ylabel="", ylim=None, grid_axis="both", legend_kw=None):
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        if ylim is not None:
            ax.set_ylim(*ylim)
        ax.grid(True, axis=grid_axis)
        if legend_kw is not None:
            ax.legend(**legend_kw)

    def label_bars(ax, bars, labels, offset, fs):
        for bar, lbl in zip(bars, labels):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + offset, lbl, ha="center", va="bottom", fontsize=fs, fontweight="bold")

    def save_fig(name):
        plt.tight_layout()
        plt.savefig(fig_dir / name, dpi=300)
        plt.close()

    # -------------------------------------------------------------------------
    # Figure 1: Exp 1 (SGD vs Full-Batch GD) & Exp 2 (One-Hot vs Scalar MSE)
    # -------------------------------------------------------------------------
    exp1, exp2 = results["exp1"], results["exp2"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.5, 4.1), dpi=300)
    ep1 = np.arange(1, len(exp1["sgd_mlp"]["val_mse"]) + 1)
    exp1_curves = [
        ("sgd_mlp", "-", C_BLUE, 2.1, f"Mini-Batch SGD (B=64): {exp1['sgd_mlp']['final_val_mse']:.4f}", f"MLP SGD (B=64): {exp1['sgd_mlp']['final_val_acc']*100:.2f}%"),
        ("gd_mlp", "--", C_RED, 2.1, f"Full-Batch GD (B=5000): {exp1['gd_mlp']['final_val_mse']:.4f}", f"MLP GD (B=5000): {exp1['gd_mlp']['final_val_acc']*100:.2f}%"),
        ("sgd_lin", ":", C_GREEN, 1.8, "Linear SGD (B=64)", f"Linear SGD: {exp1['sgd_lin']['final_val_acc']*100:.2f}%"),
        ("gd_lin", "-.", C_AMBER, 1.8, "Linear GD (B=5000)", f"Linear GD: {exp1['gd_lin']['final_val_acc']*100:.2f}%"),
    ]
    for key, ls, col, lw, lbl_mse, lbl_acc in exp1_curves:
        ax1.plot(ep1, exp1[key]["val_mse"], ls, color=col, lw=lw, label=lbl_mse)
        ax2.plot(ep1, np.array(exp1[key]["val_acc"]) * 100, ls, color=col, lw=lw, label=lbl_acc)
    style_ax(ax1, "Exp 1: Validation MSE (5,000 Subset)", "Epoch", "Validation MSE", legend_kw={"loc": "upper right", "fontsize": 7.8})
    style_ax(ax2, f"Exp 1: Validation Accuracy ({len(ep1)} Epochs)", "Epoch", "Validation Accuracy (%)", legend_kw={"loc": "lower right", "fontsize": 7.8})

    x2, w2 = np.arange(2), 0.34
    oh_accs = [exp2["lin_oh"]["final_val_acc"] * 100, exp2["mlp_oh"]["final_val_acc"] * 100]
    sc_accs = [exp2["lin_sc"]["final_val_acc"] * 100, exp2["mlp_sc"]["final_val_acc"] * 100]
    b1 = ax3.bar(x2 - w2 / 2, oh_accs, width=w2, color=C_NAVY, label="Formulation A: One-Hot (10D)")
    b2 = ax3.bar(x2 + w2 / 2, sc_accs, width=w2, color=C_RED, label="Formulation B: Scalar (1D)")
    label_bars(ax3, list(b1) + list(b2), [f"{v:.1f}%" for v in oh_accs + sc_accs], 1.5, 8.8)
    ax3.set(xticks=x2, xticklabels=["Linear\n[784, 10/1]", "1-Layer MLP\n[784, 128, 10/1]"])
    style_ax(ax3, "Exp 2: One-Hot vs Scalar Regression", ylabel="Validation Accuracy (%)", ylim=(0, 110), grid_axis="y", legend_kw={"loc": "upper left", "fontsize": 8.0})
    save_fig("fig_a2_problem6_optim.png")

    # -------------------------------------------------------------------------
    # Figure 2: Exp 3 (Depth, ReLU vs Tanh, LR Sweep) & Exp 4 (Weight Decay)
    # -------------------------------------------------------------------------
    exp3, exp4 = results["exp3"], results["exp4"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.5, 4.1), dpi=300)
    ep3 = np.arange(1, len(exp3["arch_0_lin"]["val_acc"]) + 1)
    for key, ls, col, lw, name in [
        ("arch_0_lin", "--", "k", 1.8, "0-Hidden [784,10]"),
        ("arch_1_relu", "-", C_BLUE, 2.0, "1-Hidden ReLU"),
        ("arch_1_tanh", ":", C_AMBER, 2.0, "1-Hidden Tanh"),
        ("arch_2_relu", "-", C_GREEN, 2.2, "2-Hidden ReLU"),
        ("arch_2_tanh", "-.", C_PURPLE, 2.0, "2-Hidden Tanh"),
    ]:
        ax1.plot(ep3, np.array(exp3[key]["val_acc"]) * 100, ls, color=col, lw=lw, label=f"{name}: {exp3[key]['best_val_acc']*100:.2f}%")
    style_ax(ax1, "Exp 3a: Depth & Activation (50k Train)", "Epoch", "Validation Accuracy (%)", ylim=(81, 99.5),
             legend_kw={"loc": "center right", "bbox_to_anchor": (0.99, 0.38), "fontsize": 7.5})

    lr_entries = exp3["lr_sweep"]
    bars_lr = ax2.bar([str(e["lr"]) for e in lr_entries], [e["best_val_acc"] * 100 for e in lr_entries],
                      color=[C_RED if e["diverged"] else C_BLUE for e in lr_entries], width=0.55)
    label_bars(ax2, bars_lr, ["Diverged" if e["diverged"] else f"{e['best_val_acc']*100:.2f}%" for e in lr_entries], 1.2, 8.2)
    style_ax(ax2, "Exp 3b: Learning Rate Sweep [784,128,64,10]", "Learning Rate alpha", "Best Validation Accuracy (%)", ylim=(0, 108), grid_axis="y")

    wd_entries = exp4["wd_sweep"]
    wd_labels = [f"{e['weight_decay']:.0e}" if e["weight_decay"] > 0 else "0" for e in wd_entries]
    tr_acc_wd = [e["final_train_acc"] * 100 for e in wd_entries]
    va_acc_wd = [e["final_val_acc"] * 100 for e in wd_entries]
    ax3.plot(wd_labels, tr_acc_wd, "o--", color=C_RED, lw=1.9, ms=6, label="Train Accuracy (%)")
    ax3.plot(wd_labels, va_acc_wd, "s-", color=C_NAVY, lw=2.2, ms=6, label="Validation Accuracy (%)")
    for x_i, va in enumerate(va_acc_wd):
        ax3.text(x_i - 0.14 if x_i >= 3 else x_i, va - 0.65, f"{va:.2f}%", ha="center", va="top", fontsize=7.8, fontweight="bold", color=C_NAVY)
    style_ax(ax3, "Exp 4: L2 Weight Decay Regularization", "Weight Decay lambda", "Accuracy (%)", ylim=(87.2, 99.2), legend_kw={"loc": "lower left", "fontsize": 8.2})
    save_fig("fig_a2_problem6_arch_reg.png")

    # -------------------------------------------------------------------------
    # Figure 3: Exp 5 Bonus (NumPy vs PyTorch vs Momentum+Cosine) + Test CM + Templates
    # -------------------------------------------------------------------------
    exp5 = results["exp5"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.6, 4.3), dpi=300)
    for key, fmt, col, lw, ms, name in [
        ("numpy_vanilla", "o-", C_BLUE, 2.0, 4, "NumPy Vanilla SGD"),
        ("pytorch_vanilla", "x--", C_RED, 1.8, 5, "PyTorch SGD"),
        ("numpy_momentum_cosine", "s-", C_GREEN, 2.1, 4, "NumPy Mom.+Cosine"),
    ]:
        if exp5.get(key) is not None:
            ep = np.arange(1, len(exp5[key]["val_acc"]) + 1)
            ax1.plot(ep, np.array(exp5[key]["val_acc"]) * 100, fmt, color=col, lw=lw, ms=ms, label=f"{name} ({exp5[key]['best_val_acc']*100:.2f}%)")
    style_ax(ax1, "Exp 5 (Bonus): NumPy vs PyTorch vs Momentum", "Epoch", "Validation Accuracy (%)", ylim=(93.0, 99.0), legend_kw={"loc": "lower right", "fontsize": 7.6})

    ax2.imshow(cm_test, cmap="Blues", aspect="auto")
    ax2.set(title=f"Held-Out Test Confusion Matrix (Acc = {results['final_test']['best_mlp']['test_acc']*100:.2f}%)",
            xlabel="Predicted Digit", ylabel="True Digit", xticks=range(10), yticks=range(10))
    thresh = cm_test.max() * 0.5
    for i in range(10):
        for j in range(10):
            ax2.text(j, i, f"{cm_test[i, j]}", ha="center", va="center", fontsize=6.8, color="white" if cm_test[i, j] > thresh else "#0f172a")

    # Build 2x5 mosaic of the 28x28 learned linear Ridge weight templates for digits 0..9
    mosaic, vmax = np.zeros((2 * 28, 5 * 28)), np.percentile(np.abs(W_ridge), 99)
    for d in range(10):
        r, c = divmod(d, 5)
        mosaic[r * 28 : (r + 1) * 28, c * 28 : (c + 1) * 28] = W_ridge[:, d].reshape(28, 28)
        ax3.text(c * 28 + 2, r * 28 + 6, str(d), color="black", fontsize=8.5, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.12", facecolor="white", alpha=0.8, edgecolor="none"))
    ax3.imshow(mosaic, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
    for c_line in range(1, 5):
        ax3.axvline(c_line * 28 - 0.5, color="#334155", lw=0.8)
    ax3.axhline(28 - 0.5, color="#334155", lw=0.8)
    ax3.set(xticks=[], yticks=[], title="Learned Linear Weight Templates (Digits 0-9)")
    save_fig("fig_a2_problem6_bonus_test.png")


# =============================================================================
# 7. Main Experiment Pipeline
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description="MATH502 Assignment 2 Problem 6: MNIST MLP Regression")
    parser.add_argument("--save-artifacts", action="store_true", help="Save JSON metrics and figures")
    args = parser.parse_args()

    save_artifacts, cache_dir, fig_dir, results_path = resolve_paths(force_save=args.save_artifacts)
    print("=" * 76)
    print("Problem 6: Multi-Layer Regression & Gradient Optimization on MNIST")
    print("Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)")
    print("=" * 76)

    data = load_mnist_data(cache_dir=cache_dir if save_artifacts else None, seed=42)
    print(f"Loaded MNIST: Train={data['X_train'].shape[0]}, Val={data['X_val'].shape[0]}, "
          f"Test={data['X_test'].shape[0]}, Subset={data['X_sub'].shape[0]}")

    results = {"meta": {"pytorch_available": HAS_TORCH, "class_counts_train": data["class_counts_train"]}}

    def run(dims, split="train", formulation="onehot", **kw):
        yk = "oh" if formulation == "onehot" else "sc"
        return train_numpy_mlp(
            data[f"X_{split}"], data[f"Y_{split}_{yk}"], data[f"y_{split}"],
            data["X_val"], data[f"Y_val_{yk}"], data["y_val"],
            dims, formulation=formulation, **kw,
        )

    # -------------------------------------------------------------------------
    # Experiment 1: Mini-Batch SGD (B=64) vs Full-Batch GD (B=5000)
    # -------------------------------------------------------------------------
    print("\n--- Experiment 1: Mini-Batch SGD (B=64) vs Full-Batch GD (B=5000) [5k Subset, 35 Epochs] ---")
    exp1_cfg = [
        ("sgd_mlp", [784, 128, 10], 64), ("gd_mlp", [784, 128, 10], 5000),
        ("sgd_lin", [784, 10], 64),      ("gd_lin", [784, 10], 5000),
    ]
    results["exp1"] = {k: run(d, split="sub", batch_size=bs, epochs=35, lr=0.2)[1] for k, d, bs in exp1_cfg}
    for name, m in results["exp1"].items():
        print(f"  {name:10s} | Steps={m['total_steps']:4d} | Val MSE={m['final_val_mse']:.5f} | Val Acc={m['final_val_acc']*100:6.2f}% | Time={m['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Experiment 2: Formulation A (One-Hot 10D) vs Formulation B (Scalar 1D)
    # -------------------------------------------------------------------------
    print("\n--- Experiment 2: Formulation A (One-Hot 10D) vs Formulation B (Scalar 1D) [50k Train, 15 Epochs] ---")
    exp2_cfg = [
        ("lin_oh", [784, 10], 0.1, "onehot"),      ("lin_sc", [784, 1], 0.005, "scalar"),
        ("mlp_oh", [784, 128, 10], 0.2, "onehot"), ("mlp_sc", [784, 128, 1], 0.005, "scalar"),
    ]
    results["exp2"] = {k: run(d, epochs=15, lr=lr, formulation=f)[1] for k, d, lr, f in exp2_cfg}
    for name, m in results["exp2"].items():
        print(f"  {name:10s} | Val MSE={m['final_val_mse']:.5f} | Val Acc={m['final_val_acc']*100:6.2f}% | Time={m['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Experiment 3: Depth (0, 1, 2 Hidden), ReLU vs Tanh & Learning Rate Sweep
    # -------------------------------------------------------------------------
    print("\n--- Experiment 3: Network Depth, ReLU vs Tanh & Learning Rate Exploration [50k Train] ---")
    exp3_cfg = [
        ("arch_0_lin", [784, 10], "relu", 0.1),
        ("arch_1_relu", [784, 128, 10], "relu", 0.2),     ("arch_1_tanh", [784, 128, 10], "tanh", 0.2),
        ("arch_2_relu", [784, 128, 64, 10], "relu", 0.2), ("arch_2_tanh", [784, 128, 64, 10], "tanh", 0.2),
    ]
    exp3_runs = {k: run(d, activation=act, epochs=18, lr=lr) for k, d, act, lr in exp3_cfg}
    m_0lin, m_1relu = exp3_runs["arch_0_lin"][0], exp3_runs["arch_1_relu"][0]

    lr_sweep = []
    for alpha in [0.01, 0.05, 0.2, 0.5, 2.0]:
        _, m_lr = run([784, 128, 64, 10], epochs=10, lr=alpha)
        m_lr["lr"] = alpha
        lr_sweep.append(m_lr)
        print(f"  LR={alpha:5.2f} | Best Val Acc={m_lr['best_val_acc']*100:6.2f}% | Final Val MSE={m_lr['final_val_mse']:.5f} | Diverged={m_lr['diverged']}")

    results["exp3"] = {**{k: v[1] for k, v in exp3_runs.items()}, "lr_sweep": lr_sweep}
    for name in [k for k, *_ in exp3_cfg]:
        m = results["exp3"][name]
        print(f"  {name:12s} | Val MSE={m['final_val_mse']:.5f} | Best Val Acc={m['best_val_acc']*100:6.2f}% | Time={m['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Experiment 4: Regularization / Weight Decay Sweep
    # -------------------------------------------------------------------------
    print("\n--- Experiment 4: L2 Weight Decay Regularization [784, 128, 64, 10] ---")
    wd_sweep = []
    for wd in [0.0, 1e-4, 5e-4, 1e-3, 5e-3]:
        _, m_wd = run([784, 128, 64, 10], epochs=15, lr=0.2, weight_decay=wd)
        m_wd["weight_decay"] = wd
        m_wd["gen_gap_acc"] = m_wd["final_train_acc"] - m_wd["final_val_acc"]
        wd_sweep.append(m_wd)
        print(f"  lambda={wd:.0e} | Train Acc={m_wd['final_train_acc']*100:6.2f}% | Val Acc={m_wd['final_val_acc']*100:6.2f}% | "
              f"Gap={m_wd['gen_gap_acc']*100:+5.2f}% | ||W||_F={m_wd['weight_norm']:.2f}")
    results["exp4"] = {"wd_sweep": wd_sweep}

    # Pick best validation weight decay for bonus & final test model
    best_wd = max(wd_sweep, key=lambda e: e["best_val_acc"])["weight_decay"]

    # -------------------------------------------------------------------------
    # Experiment 5 (Bonus): NumPy vs PyTorch, Closed-Form Ridge, Momentum+Cosine
    # -------------------------------------------------------------------------
    print("\n--- Experiment 5 (Bonus): Method Comparison & Creative Upgrades ---")
    _, exp5_np = run([784, 128, 64, 10], epochs=12, lr=0.2, weight_decay=1e-4)
    exp5_pt = train_pytorch_mlp_parity(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 64, 10], batch_size=64, epochs=12, lr=0.2, weight_decay=1e-4, seed=42,
    )
    W_ridge, b_ridge, ridge_val_mse, ridge_val_acc, ridge_time = solve_closed_form_ridge(
        data["X_train"], data["Y_train_oh"], data["X_val"], data["Y_val_oh"], data["y_val"], weight_decay=1e-4
    )
    m_best_mlp, exp5_mom_cos = run(
        [784, 128, 64, 10], epochs=20, lr=0.15, weight_decay=best_wd, momentum=0.9, cosine_lr=True
    )
    results["exp5"] = {
        "numpy_vanilla": exp5_np, "pytorch_vanilla": exp5_pt,
        "closed_form_ridge": {"val_mse": ridge_val_mse, "val_acc": ridge_val_acc, "elapsed_s": ridge_time},
        "numpy_momentum_cosine": exp5_mom_cos, "selected_weight_decay": best_wd,
    }
    print(f"  NumPy Vanilla SGD (12 ep)   | Val MSE={exp5_np['final_val_mse']:.5f} | Val Acc={exp5_np['final_val_acc']*100:6.2f}% | Time={exp5_np['elapsed_s']:.2f}s")
    if exp5_pt is not None:
        print(f"  PyTorch Autograd (12 ep)    | Val MSE={exp5_pt['final_val_mse']:.5f} | Val Acc={exp5_pt['final_val_acc']*100:6.2f}% | Time={exp5_pt['elapsed_s']:.2f}s")
    print(f"  Closed-Form Ridge [784,10]  | Val MSE={ridge_val_mse:.5f} | Val Acc={ridge_val_acc*100:6.2f}% | Time={ridge_time:.3f}s")
    print(f"  NumPy Momentum+Cosine (20ep)| Val MSE={exp5_mom_cos['final_val_mse']:.5f} | Best Val Acc={exp5_mom_cos['best_val_acc']*100:6.2f}% | Time={exp5_mom_cos['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Final Evaluation on Untouched 10,000 Held-Out Test Set (EVALUATED ONCE)
    # -------------------------------------------------------------------------
    print("\n--- Final Evaluation on Untouched 10,000 Held-Out Test Images (Evaluated ONCE) ---")
    test_eval = {
        k: m.evaluate(data["X_test"], data["Y_test_oh"], data["y_test"], "onehot")
        for k, m in [("linear_sgd", m_0lin), ("mlp_1hidden_relu", m_1relu), ("best_mlp", m_best_mlp)]
    }
    Y_test_ridge = data["X_test"].astype(np.float64) @ W_ridge + b_ridge
    test_ridge_mse = float(np.mean((Y_test_ridge - data["Y_test_oh"]) ** 2))
    test_ridge_acc = float(np.mean(np.argmax(Y_test_ridge, axis=1) == data["y_test"]))

    cm_test, per_class_test = compute_confusion_and_f1(data["y_test"], test_eval["best_mlp"][2])
    results["final_test"] = {
        "linear_sgd": {"test_mse": test_eval["linear_sgd"][0], "test_acc": test_eval["linear_sgd"][1]},
        "linear_ridge": {"test_mse": test_ridge_mse, "test_acc": test_ridge_acc},
        "mlp_1hidden_relu": {"test_mse": test_eval["mlp_1hidden_relu"][0], "test_acc": test_eval["mlp_1hidden_relu"][1]},
        "best_mlp": {"test_mse": test_eval["best_mlp"][0], "test_acc": test_eval["best_mlp"][1],
                     "confusion_matrix": cm_test.tolist(), "per_class": per_class_test},
    }
    for label, key in [
        ("0-Layer Linear SGD   [784,10]       ", "linear_sgd"),
        ("0-Layer Ridge Exact  [784,10]       ", "linear_ridge"),
        ("1-Layer ReLU MLP     [784,128,10]   ", "mlp_1hidden_relu"),
        ("2-Layer Mom.+Cosine  [784,128,64,10]", "best_mlp"),
    ]:
        m = results["final_test"][key]
        print(f"  {label} | Test MSE={m['test_mse']:.5f} | Test Acc={m['test_acc']*100:6.2f}%")

    if save_artifacts:
        with open(results_path, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2)
        generate_figures(results, cm_test, W_ridge, fig_dir)
        print(f"\nSaved metrics JSON to {results_path} and 3 diagnostic figures in {fig_dir}")

    print("\nProblem 6 Complete.")


if __name__ == "__main__":
    main()
