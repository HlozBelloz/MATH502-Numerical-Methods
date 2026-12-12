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
    a2_dir = None

    if (parent_dir / "assignment 2").is_dir():
        a2_dir = parent_dir / "assignment 2"
    elif script_dir.name == "scripts" and (parent_dir / "figures").is_dir():
        a2_dir = parent_dir

    save_artifacts = force_save or (a2_dir is not None)
    if a2_dir is None:
        a2_dir = script_dir

    cache_dir = a2_dir / "data_cache"
    fig_dir = a2_dir / "figures"
    results_path = a2_dir / "problem6_results.json"
    return save_artifacts, cache_dir, fig_dir, results_path


# =============================================================================
# 2. Dataset Loading, Integrity Verification, Splitting & Scaling
# =============================================================================
def load_mnist_data(cache_dir: Path | None = None, seed: int = 42):
    cache_file = (cache_dir / "mnist_784.npz") if cache_dir is not None else None
    if cache_file is not None and cache_file.exists():
        npz = np.load(cache_file)
        X_raw = npz["X"]
        y_raw = npz["y"]
    else:
        print("Fetching mnist_784 via scikit-learn OpenML...")
        mnist = fetch_openml("mnist_784", version=1, as_frame=False, parser="liac-arff")
        X_raw = mnist.data.astype(np.uint8)
        y_raw = mnist.target.astype(np.int64)
        if cache_file is not None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(cache_file, X=X_raw, y=y_raw)

    # Data integrity assertions before any splitting/preprocessing
    assert X_raw.shape == (70000, 784), f"Unexpected X shape: {X_raw.shape}"
    assert y_raw.shape == (70000,), f"Unexpected y shape: {y_raw.shape}"
    assert not np.isnan(X_raw).any(), "NaN detected in MNIST features"
    assert not np.isnan(y_raw).any(), "NaN detected in MNIST labels"
    assert X_raw.min() >= 0 and X_raw.max() <= 255, "Pixel range out of [0, 255]"

    # Standard MNIST split FIRST (60,000 dev / 10,000 held-out test) before scaling
    X_dev_raw, y_dev = X_raw[:60000], y_raw[:60000]
    X_test_raw, y_test = X_raw[60000:], y_raw[60000:]

    # Stratified split of 60,000 -> 50,000 train + 10,000 validation
    sss_val = StratifiedShuffleSplit(n_splits=1, test_size=10000, random_state=seed)
    train_idx, val_idx = next(sss_val.split(X_dev_raw, y_dev))
    X_train_raw, y_train = X_dev_raw[train_idx], y_dev[train_idx]
    X_val_raw, y_val = X_dev_raw[val_idx], y_dev[val_idx]

    # Stratified 5,000-image subset from 50,000 training images for Full-Batch vs SGD
    sss_sub = StratifiedShuffleSplit(n_splits=1, train_size=5000, random_state=seed)
    sub_idx, _ = next(sss_sub.split(X_train_raw, y_train))
    X_sub_raw, y_sub = X_train_raw[sub_idx], y_train[sub_idx]

    # Independent [0, 1] normalization per split
    X_train = X_train_raw.astype(np.float32) / 255.0
    X_val = X_val_raw.astype(np.float32) / 255.0
    X_test = X_test_raw.astype(np.float32) / 255.0
    X_sub = X_sub_raw.astype(np.float32) / 255.0

    # Formulation A (One-Hot 10D) and Formulation B (Scalar 1D) targets
    def to_one_hot(y):
        oh = np.zeros((y.shape[0], 10), dtype=np.float32)
        oh[np.arange(y.shape[0]), y] = 1.0
        return oh

    data = {
        "X_train": X_train,
        "y_train": y_train,
        "Y_train_oh": to_one_hot(y_train),
        "Y_train_sc": y_train.astype(np.float32).reshape(-1, 1),
        "X_val": X_val,
        "y_val": y_val,
        "Y_val_oh": to_one_hot(y_val),
        "Y_val_sc": y_val.astype(np.float32).reshape(-1, 1),
        "X_test": X_test,
        "y_test": y_test,
        "Y_test_oh": to_one_hot(y_test),
        "Y_test_sc": y_test.astype(np.float32).reshape(-1, 1),
        "X_sub": X_sub,
        "y_sub": y_sub,
        "Y_sub_oh": to_one_hot(y_sub),
        "class_counts_train": np.bincount(y_train, minlength=10).tolist(),
        "class_counts_val": np.bincount(y_val, minlength=10).tolist(),
        "class_counts_test": np.bincount(y_test, minlength=10).tolist(),
    }
    return data


# =============================================================================
# 3. First-Principles NumPy Multi-Layer Perceptron (MSE Regression)
# =============================================================================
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

        self.W = []
        self.b = []
        self.vW = []
        self.vb = []

        for l in range(self.num_layers):
            d_in = self.layer_dims[l]
            d_out = self.layer_dims[l + 1]
            is_hidden = l < (self.num_layers - 1)
            if is_hidden and self.activation == "relu":
                scale = math.sqrt(2.0 / d_in)  # He initialization
            elif is_hidden and self.activation == "tanh":
                scale = math.sqrt(1.0 / d_in)  # Xavier / LeCun initialization
            else:
                scale = math.sqrt(1.0 / d_in)

            W_l = (rng.standard_normal((d_in, d_out)) * scale).astype(np.float32)
            b_l = np.zeros((1, d_out), dtype=np.float32)
            self.W.append(W_l)
            self.b.append(b_l)
            self.vW.append(np.zeros_like(W_l))
            self.vb.append(np.zeros_like(b_l))

        self.cache_H = []
        self.cache_Z = []
        self.dW = [None] * self.num_layers
        self.db = [None] * self.num_layers

    def forward(self, X):
        H = X
        self.cache_H = [H]
        self.cache_Z = []

        for l in range(self.num_layers):
            Z = H @ self.W[l] + self.b[l]
            self.cache_Z.append(Z)
            if l < self.num_layers - 1:
                if self.activation == "relu":
                    H = np.maximum(0.0, Z)
                elif self.activation == "tanh":
                    H = np.tanh(Z)
                else:
                    raise ValueError(f"Unsupported activation: {self.activation}")
            else:
                H = Z  # Linear regression output layer
            self.cache_H.append(H)
        return H

    def backward(self, Y):
        B, k = Y.shape
        Y_hat = self.cache_H[-1]
        # Derivative of (1 / (B*k)) * ||Y_hat - Y||_F^2 w.r.t. Y_hat
        delta = (2.0 / (B * k)) * (Y_hat - Y)

        for l in range(self.num_layers - 1, -1, -1):
            H_prev = self.cache_H[l]
            self.dW[l] = H_prev.T @ delta
            self.db[l] = np.sum(delta, axis=0, keepdims=True)

            if l > 0:
                delta_act = delta @ self.W[l].T
                if self.activation == "relu":
                    delta = delta_act * (self.cache_Z[l - 1] > 0.0)
                elif self.activation == "tanh":
                    delta = delta_act * (1.0 - self.cache_H[l] ** 2)

    def step(self, lr, weight_decay=0.0, momentum=0.0):
        for l in range(self.num_layers):
            gW = self.dW[l] + weight_decay * self.W[l]
            gb = self.db[l]  # Bias is not regularized
            if momentum > 0.0:
                self.vW[l] = momentum * self.vW[l] + gW
                self.vb[l] = momentum * self.vb[l] + gb
                self.W[l] -= lr * self.vW[l]
                self.b[l] -= lr * self.vb[l]
            else:
                self.W[l] -= lr * gW
                self.b[l] -= lr * gb

    def weight_frobenius_norm(self):
        return float(math.sqrt(sum(float(np.sum(w * w)) for w in self.W)))

    def predict_raw(self, X, chunk_size=2048):
        preds = []
        for start in range(0, X.shape[0], chunk_size):
            H = X[start : start + chunk_size]
            for l in range(self.num_layers):
                Z = H @ self.W[l] + self.b[l]
                if l < self.num_layers - 1:
                    H = np.maximum(0.0, Z) if self.activation == "relu" else np.tanh(Z)
                else:
                    H = Z
            preds.append(H)
        return np.vstack(preds)

    def evaluate(self, X, Y_target, y_digits, formulation="onehot"):
        Y_hat = self.predict_raw(X)
        mse = float(np.mean((Y_hat - Y_target) ** 2))
        if formulation == "onehot":
            preds = np.argmax(Y_hat, axis=1)
        else:
            preds = np.clip(np.rint(Y_hat[:, 0]), 0, 9).astype(np.int64)
        acc = float(np.mean(preds == y_digits))
        return mse, acc, preds, Y_hat


def train_numpy_mlp(
    X_train,
    Y_train,
    y_train_digits,
    X_val,
    Y_val,
    y_val_digits,
    layer_dims,
    activation="relu",
    batch_size=64,
    epochs=20,
    lr=0.2,
    weight_decay=0.0,
    momentum=0.0,
    cosine_lr=False,
    formulation="onehot",
    seed=42,
):
    model = NumPyMLP(layer_dims, activation=activation, seed=seed)
    rng = np.random.default_rng(seed + 100)
    N = X_train.shape[0]

    hist_train_mse = []
    hist_val_mse = []
    hist_train_acc = []
    hist_val_acc = []
    total_steps = 0
    diverged = False
    t_start = time.perf_counter()

    for ep in range(epochs):
        if cosine_lr:
            lr_ep = 0.005 + 0.5 * (lr - 0.005) * (1.0 + math.cos(math.pi * ep / max(epochs, 1)))
        else:
            lr_ep = lr

        tr_sq_sum = 0.0
        tr_elems = 0
        tr_correct = 0

        with np.errstate(over="ignore", invalid="ignore"):
            if batch_size >= N:
                Y_hat_b = model.forward(X_train)
                if not np.isfinite(Y_hat_b).all():
                    diverged = True
                else:
                    tr_sq_sum = float(np.sum((Y_hat_b - Y_train) ** 2))
                    tr_elems = Y_train.size
                    if formulation == "onehot":
                        tr_correct = int(np.sum(np.argmax(Y_hat_b, axis=1) == y_train_digits))
                    else:
                        tr_correct = int(np.sum(np.clip(np.rint(Y_hat_b[:, 0]), 0, 9).astype(np.int64) == y_train_digits))
                    model.backward(Y_train)
                    model.step(lr_ep, weight_decay=weight_decay, momentum=momentum)
                total_steps += 1
            else:
                perm = rng.permutation(N)
                for start in range(0, N, batch_size):
                    idx = perm[start : start + batch_size]
                    X_b = X_train[idx]
                    Y_b = Y_train[idx]
                    Y_hat_b = model.forward(X_b)
                    if not np.isfinite(Y_hat_b).all() or float(np.mean((Y_hat_b - Y_b) ** 2)) > 1e6:
                        diverged = True
                        break
                    tr_sq_sum += float(np.sum((Y_hat_b - Y_b) ** 2))
                    tr_elems += Y_b.size
                    if formulation == "onehot":
                        tr_correct += int(np.sum(np.argmax(Y_hat_b, axis=1) == y_train_digits[idx]))
                    else:
                        tr_correct += int(np.sum(np.clip(np.rint(Y_hat_b[:, 0]), 0, 9).astype(np.int64) == y_train_digits[idx]))
                    model.backward(Y_b)
                    model.step(lr_ep, weight_decay=weight_decay, momentum=momentum)
                    total_steps += 1

        if diverged:
            hist_train_mse.append(float("nan"))
            hist_val_mse.append(float("nan"))
            hist_train_acc.append(0.1)
            hist_val_acc.append(0.1)
            break

        tr_mse = tr_sq_sum / max(tr_elems, 1)
        tr_acc = tr_correct / float(N)
        va_mse, va_acc, _, _ = model.evaluate(X_val, Y_val, y_val_digits, formulation)

        if not (math.isfinite(tr_mse) and math.isfinite(va_mse)) or tr_mse > 1e6:
            diverged = True
            hist_train_mse.append(float("nan"))
            hist_val_mse.append(float("nan"))
            hist_train_acc.append(tr_acc)
            hist_val_acc.append(va_acc)
            break

        hist_train_mse.append(tr_mse)
        hist_val_mse.append(va_mse)
        hist_train_acc.append(tr_acc)
        hist_val_acc.append(va_acc)

    if not diverged:
        final_tr_mse, final_tr_acc, _, _ = model.evaluate(X_train, Y_train, y_train_digits, formulation)
        hist_train_mse[-1] = final_tr_mse
        hist_train_acc[-1] = final_tr_acc

    elapsed = time.perf_counter() - t_start
    return model, {
        "train_mse": hist_train_mse,
        "val_mse": hist_val_mse,
        "train_acc": hist_train_acc,
        "val_acc": hist_val_acc,
        "final_train_mse": hist_train_mse[-1],
        "final_val_mse": hist_val_mse[-1],
        "final_train_acc": hist_train_acc[-1],
        "final_val_acc": hist_val_acc[-1],
        "best_val_acc": max(hist_val_acc),
        "weight_norm": model.weight_frobenius_norm() if not diverged else float("nan"),
        "total_steps": total_steps,
        "elapsed_s": elapsed,
        "diverged": diverged,
    }


# =============================================================================
# 4. Closed-Form Analytical Ridge Solver & PyTorch Parity Trainer (Bonus)
# =============================================================================
def solve_closed_form_ridge(X_train, Y_train_oh, X_val, Y_val_oh, y_val, weight_decay=1e-4):
    """Exact convex optimum of (1/(N*k))||X_aug*W - Y||_F^2 + (lambda/2)||W||_F^2."""
    t0 = time.perf_counter()
    N, k = Y_train_oh.shape
    X_aug = np.hstack([X_train.astype(np.float64), np.ones((N, 1), dtype=np.float64)])
    Y64 = Y_train_oh.astype(np.float64)

    reg_diag = np.ones(X_aug.shape[1], dtype=np.float64)
    reg_diag[-1] = 0.0  # Bias term unpenalized
    scale = (N * k * weight_decay) / 2.0

    A_mat = X_aug.T @ X_aug + np.diag(scale * reg_diag)
    B_mat = X_aug.T @ Y64
    W_aug = np.linalg.solve(A_mat, B_mat)

    W_lin = W_aug[:-1, :]
    b_lin = W_aug[-1:, :]
    X_val64 = X_val.astype(np.float64)
    Y_hat_val = X_val64 @ W_lin + b_lin
    val_mse = float(np.mean((Y_hat_val - Y_val_oh) ** 2))
    val_acc = float(np.mean(np.argmax(Y_hat_val, axis=1) == y_val))
    elapsed = time.perf_counter() - t0
    return W_lin, b_lin, val_mse, val_acc, elapsed


def train_pytorch_mlp_parity(
    X_train,
    Y_train,
    y_train_digits,
    X_val,
    Y_val,
    y_val_digits,
    layer_dims,
    batch_size=64,
    epochs=20,
    lr=0.2,
    weight_decay=1e-4,
    seed=42,
):
    if not HAS_TORCH:
        return None

    # Initialize from identical NumPy weights for exact algorithmic parity comparison
    np_ref = NumPyMLP(layer_dims, activation="relu", seed=seed)
    layers = []
    weights_params = []
    bias_params = []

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
        [
            {"params": weights_params, "weight_decay": weight_decay},
            {"params": bias_params, "weight_decay": 0.0},
        ],
        lr=lr,
    )

    X_tr_t = torch.from_numpy(X_train)
    Y_tr_t = torch.from_numpy(Y_train)
    X_va_t = torch.from_numpy(X_val)
    Y_va_t = torch.from_numpy(Y_val)

    rng = np.random.default_rng(seed + 100)
    N = X_train.shape[0]
    hist_val_mse = []
    hist_val_acc = []
    t_start = time.perf_counter()

    for _ in range(epochs):
        perm = rng.permutation(N)
        net.train()
        for start in range(0, N, batch_size):
            idx = perm[start : start + batch_size]
            optimizer.zero_grad()
            out = net(X_tr_t[idx])
            loss = criterion(out, Y_tr_t[idx])
            loss.backward()
            optimizer.step()

        net.eval()
        with torch.no_grad():
            va_out = net(X_va_t)
            va_mse = float(criterion(va_out, Y_va_t).item())
            va_preds = torch.argmax(va_out, dim=1).numpy()
            va_acc = float(np.mean(va_preds == y_val_digits))
        hist_val_mse.append(va_mse)
        hist_val_acc.append(va_acc)

    elapsed = time.perf_counter() - t_start
    return {
        "val_mse": hist_val_mse,
        "val_acc": hist_val_acc,
        "final_val_mse": hist_val_mse[-1],
        "final_val_acc": hist_val_acc[-1],
        "best_val_acc": max(hist_val_acc),
        "elapsed_s": elapsed,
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
        tp = int(cm[c, c])
        fp = int(np.sum(cm[:, c]) - tp)
        fn = int(np.sum(cm[c, :]) - tp)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        per_class.append({"digit": c, "precision": prec, "recall": rec, "f1": f1, "support": int(np.sum(cm[c, :]))})
    return cm, per_class


# =============================================================================
# 6. High-Resolution Diagnostic Plotting
# =============================================================================
def generate_figures(results, cm_test, W_ridge, fig_dir: Path):
    fig_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "axes.edgecolor": "#cbd5e1",
        "axes.linewidth": 1.1,
        "grid.color": "#cbd5e1",
        "grid.linewidth": 0.65,
        "grid.alpha": 0.75,
        "legend.frameon": True,
        "legend.edgecolor": "#cbd5e1",
        "legend.fontsize": 8.6,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })

    C_NAVY, C_BLUE, C_RED, C_GREEN, C_PURPLE, C_AMBER = (
        "#1e3a8a", "#2563eb", "#dc2626", "#10b981", "#7c3aed", "#f59e0b"
    )

    # -------------------------------------------------------------------------
    # Figure 1: Exp 1 (SGD vs Full-Batch GD) & Exp 2 (One-Hot vs Scalar MSE)
    # -------------------------------------------------------------------------
    exp1 = results["exp1"]
    exp2 = results["exp2"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.5, 4.1), dpi=300)

    ep1 = np.arange(1, len(exp1["sgd_mlp"]["val_mse"]) + 1)
    ax1.plot(ep1, exp1["sgd_mlp"]["val_mse"], "-", color=C_BLUE, lw=2.1, label=f"Mini-Batch SGD (B=64): {exp1['sgd_mlp']['final_val_mse']:.4f}")
    ax1.plot(ep1, exp1["gd_mlp"]["val_mse"], "--", color=C_RED, lw=2.1, label=f"Full-Batch GD (B=5000): {exp1['gd_mlp']['final_val_mse']:.4f}")
    ax1.plot(ep1, exp1["sgd_lin"]["val_mse"], ":", color=C_GREEN, lw=1.8, label="Linear SGD (B=64)")
    ax1.plot(ep1, exp1["gd_lin"]["val_mse"], "-.", color=C_AMBER, lw=1.8, label="Linear GD (B=5000)")
    ax1.set_title("Exp 1: Validation MSE (5,000 Subset)")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Validation MSE")
    ax1.grid(True)
    ax1.legend(loc="upper right", fontsize=7.8)

    ax2.plot(ep1, np.array(exp1["sgd_mlp"]["val_acc"]) * 100, "-", color=C_BLUE, lw=2.1, label=f"MLP SGD (B=64): {exp1['sgd_mlp']['final_val_acc']*100:.2f}%")
    ax2.plot(ep1, np.array(exp1["gd_mlp"]["val_acc"]) * 100, "--", color=C_RED, lw=2.1, label=f"MLP GD (B=5000): {exp1['gd_mlp']['final_val_acc']*100:.2f}%")
    ax2.plot(ep1, np.array(exp1["sgd_lin"]["val_acc"]) * 100, ":", color=C_GREEN, lw=1.8, label=f"Linear SGD: {exp1['sgd_lin']['final_val_acc']*100:.2f}%")
    ax2.plot(ep1, np.array(exp1["gd_lin"]["val_acc"]) * 100, "-.", color=C_AMBER, lw=1.8, label=f"Linear GD: {exp1['gd_lin']['final_val_acc']*100:.2f}%")
    ax2.set_title(f"Exp 1: Validation Accuracy ({len(ep1)} Epochs)")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Validation Accuracy (%)")
    ax2.grid(True)
    ax2.legend(loc="lower right", fontsize=7.8)

    labels2 = ["Linear\n[784, 10/1]", "1-Layer MLP\n[784, 128, 10/1]"]
    x2 = np.arange(len(labels2))
    w2 = 0.34
    oh_accs = [exp2["lin_oh"]["final_val_acc"] * 100, exp2["mlp_oh"]["final_val_acc"] * 100]
    sc_accs = [exp2["lin_sc"]["final_val_acc"] * 100, exp2["mlp_sc"]["final_val_acc"] * 100]
    b1 = ax3.bar(x2 - w2 / 2, oh_accs, width=w2, color=C_NAVY, label="Formulation A: One-Hot (10D)")
    b2 = ax3.bar(x2 + w2 / 2, sc_accs, width=w2, color=C_RED, label="Formulation B: Scalar (1D)")
    for bar, val in zip(list(b1) + list(b2), oh_accs + sc_accs):
        ax3.text(bar.get_x() + bar.get_width() / 2, val + 1.5, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold")
    ax3.set_ylim(0, 110)
    ax3.set_xticks(x2)
    ax3.set_xticklabels(labels2)
    ax3.set_title("Exp 2: One-Hot vs Scalar Regression")
    ax3.set_ylabel("Validation Accuracy (%)")
    ax3.grid(True, axis="y")
    ax3.legend(loc="upper left", fontsize=8.0)

    plt.tight_layout()
    plt.savefig(fig_dir / "fig_a2_problem6_optim.png", dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Figure 2: Exp 3 (Depth, ReLU vs Tanh, LR Sweep) & Exp 4 (Weight Decay)
    # -------------------------------------------------------------------------
    exp3 = results["exp3"]
    exp4 = results["exp4"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.5, 4.1), dpi=300)

    ep3 = np.arange(1, len(exp3["arch_0_lin"]["val_acc"]) + 1)
    ax1.plot(ep3, np.array(exp3["arch_0_lin"]["val_acc"]) * 100, "k--", lw=1.8, label=f"0-Hidden [784,10]: {exp3['arch_0_lin']['best_val_acc']*100:.2f}%")
    ax1.plot(ep3, np.array(exp3["arch_1_relu"]["val_acc"]) * 100, "-", color=C_BLUE, lw=2.0, label=f"1-Hidden ReLU: {exp3['arch_1_relu']['best_val_acc']*100:.2f}%")
    ax1.plot(ep3, np.array(exp3["arch_1_tanh"]["val_acc"]) * 100, ":", color=C_AMBER, lw=2.0, label=f"1-Hidden Tanh: {exp3['arch_1_tanh']['best_val_acc']*100:.2f}%")
    ax1.plot(ep3, np.array(exp3["arch_2_relu"]["val_acc"]) * 100, "-", color=C_GREEN, lw=2.2, label=f"2-Hidden ReLU: {exp3['arch_2_relu']['best_val_acc']*100:.2f}%")
    ax1.plot(ep3, np.array(exp3["arch_2_tanh"]["val_acc"]) * 100, "-.", color=C_PURPLE, lw=2.0, label=f"2-Hidden Tanh: {exp3['arch_2_tanh']['best_val_acc']*100:.2f}%")
    ax1.set_title("Exp 3a: Depth & Activation (50k Train)")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Validation Accuracy (%)")
    ax1.set_ylim(81, 99.5)
    ax1.grid(True)
    ax1.legend(loc="center right", bbox_to_anchor=(0.99, 0.38), fontsize=7.5)

    lr_entries = exp3["lr_sweep"]
    lr_labels = [str(e["lr"]) for e in lr_entries]
    lr_accs = [e["best_val_acc"] * 100 for e in lr_entries]
    lr_cols = [C_RED if e["diverged"] else C_BLUE for e in lr_entries]
    bars_lr = ax2.bar(lr_labels, lr_accs, color=lr_cols, width=0.55)
    for bar, e in zip(bars_lr, lr_entries):
        lbl = "Diverged" if e["diverged"] else f"{e['best_val_acc']*100:.2f}%"
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.2, lbl, ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax2.set_ylim(0, 108)
    ax2.set_title("Exp 3b: Learning Rate Sweep [784,128,64,10]")
    ax2.set_xlabel("Learning Rate alpha")
    ax2.set_ylabel("Best Validation Accuracy (%)")
    ax2.grid(True, axis="y")

    wd_entries = exp4["wd_sweep"]
    wd_labels = [f"{e['weight_decay']:.0e}" if e["weight_decay"] > 0 else "0" for e in wd_entries]
    tr_acc_wd = [e["final_train_acc"] * 100 for e in wd_entries]
    va_acc_wd = [e["final_val_acc"] * 100 for e in wd_entries]
    ax3.plot(wd_labels, tr_acc_wd, "o--", color=C_RED, lw=1.9, ms=6, label="Train Accuracy (%)")
    ax3.plot(wd_labels, va_acc_wd, "s-", color=C_NAVY, lw=2.2, ms=6, label="Validation Accuracy (%)")
    for x_i, (ta, va) in enumerate(zip(tr_acc_wd, va_acc_wd)):
        x_off = x_i - 0.14 if x_i >= 3 else x_i
        y_off = va - 0.65
        ax3.text(x_off, y_off, f"{va:.2f}%", ha="center", va="top", fontsize=7.8, fontweight="bold", color=C_NAVY)
    ax3.set_ylim(87.2, 99.2)
    ax3.set_title("Exp 4: L2 Weight Decay Regularization")
    ax3.set_xlabel("Weight Decay lambda")
    ax3.set_ylabel("Accuracy (%)")
    ax3.grid(True)
    ax3.legend(loc="lower left", fontsize=8.2)

    plt.tight_layout()
    plt.savefig(fig_dir / "fig_a2_problem6_arch_reg.png", dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # Figure 3: Exp 5 Bonus (NumPy vs PyTorch vs Momentum+Cosine) + Test CM + Templates
    # -------------------------------------------------------------------------
    exp5 = results["exp5"]
    fig = plt.figure(figsize=(13.6, 4.3), dpi=300)

    ax1 = fig.add_subplot(1, 3, 1)
    ep5 = np.arange(1, len(exp5["numpy_vanilla"]["val_acc"]) + 1)
    ax1.plot(ep5, np.array(exp5["numpy_vanilla"]["val_acc"]) * 100, "o-", color=C_BLUE, lw=2.0, ms=4, label=f"NumPy Vanilla SGD ({exp5['numpy_vanilla']['best_val_acc']*100:.2f}%)")
    if exp5.get("pytorch_vanilla") is not None:
        ax1.plot(ep5, np.array(exp5["pytorch_vanilla"]["val_acc"]) * 100, "x--", color=C_RED, lw=1.8, ms=5, label=f"PyTorch SGD ({exp5['pytorch_vanilla']['best_val_acc']*100:.2f}%)")
    ep_mom = np.arange(1, len(exp5["numpy_momentum_cosine"]["val_acc"]) + 1)
    ax1.plot(ep_mom, np.array(exp5["numpy_momentum_cosine"]["val_acc"]) * 100, "s-", color=C_GREEN, lw=2.1, ms=4, label=f"NumPy Mom.+Cosine ({exp5['numpy_momentum_cosine']['best_val_acc']*100:.2f}%)")
    ax1.set_title("Exp 5 (Bonus): NumPy vs PyTorch vs Momentum")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Validation Accuracy (%)")
    ax1.set_ylim(93.0, 99.0)
    ax1.grid(True)
    ax1.legend(loc="lower right", fontsize=7.6)

    ax2 = fig.add_subplot(1, 3, 2)
    im = ax2.imshow(cm_test, cmap="Blues", aspect="auto")
    ax2.set_title(f"Held-Out Test Confusion Matrix (Acc = {results['final_test']['best_mlp']['test_acc']*100:.2f}%)")
    ax2.set_xlabel("Predicted Digit")
    ax2.set_ylabel("True Digit")
    ax2.set_xticks(range(10))
    ax2.set_yticks(range(10))
    thresh = cm_test.max() * 0.5
    for i in range(10):
        for j in range(10):
            val = cm_test[i, j]
            ax2.text(j, i, f"{val}", ha="center", va="center", fontsize=6.8, color="white" if val > thresh else "#0f172a")

    ax3 = fig.add_subplot(1, 3, 3)
    # Build 2x5 mosaic of the 28x28 learned linear Ridge weight templates for digits 0..9
    mosaic = np.zeros((2 * 28, 5 * 28))
    vmax = np.percentile(np.abs(W_ridge), 99)
    for d in range(10):
        r, c = divmod(d, 5)
        mosaic[r * 28 : (r + 1) * 28, c * 28 : (c + 1) * 28] = W_ridge[:, d].reshape(28, 28)
    ax3.imshow(mosaic, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
    for d in range(10):
        r, c = divmod(d, 5)
        ax3.text(c * 28 + 2, r * 28 + 6, str(d), color="black", fontsize=8.5, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.12", facecolor="white", alpha=0.8, edgecolor="none"))
    for c_line in range(1, 5):
        ax3.axvline(c_line * 28 - 0.5, color="#334155", lw=0.8)
    ax3.axhline(28 - 0.5, color="#334155", lw=0.8)
    ax3.set_xticks([])
    ax3.set_yticks([])
    ax3.set_title("Learned Linear Weight Templates (Digits 0-9)")

    plt.tight_layout()
    plt.savefig(fig_dir / "fig_a2_problem6_bonus_test.png", dpi=300)
    plt.close()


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

    # -------------------------------------------------------------------------
    # Experiment 1: Mini-Batch SGD (B=64) vs Full-Batch GD (B=5000)
    # -------------------------------------------------------------------------
    print("\n--- Experiment 1: Mini-Batch SGD (B=64) vs Full-Batch GD (B=5000) [5k Subset, 35 Epochs] ---")
    _, exp1_sgd_mlp = train_numpy_mlp(
        data["X_sub"], data["Y_sub_oh"], data["y_sub"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 10], activation="relu", batch_size=64, epochs=35, lr=0.2, seed=42
    )
    _, exp1_gd_mlp = train_numpy_mlp(
        data["X_sub"], data["Y_sub_oh"], data["y_sub"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 10], activation="relu", batch_size=5000, epochs=35, lr=0.2, seed=42
    )
    _, exp1_sgd_lin = train_numpy_mlp(
        data["X_sub"], data["Y_sub_oh"], data["y_sub"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 10], activation="relu", batch_size=64, epochs=35, lr=0.2, seed=42
    )
    _, exp1_gd_lin = train_numpy_mlp(
        data["X_sub"], data["Y_sub_oh"], data["y_sub"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 10], activation="relu", batch_size=5000, epochs=35, lr=0.2, seed=42
    )
    results["exp1"] = {
        "sgd_mlp": exp1_sgd_mlp, "gd_mlp": exp1_gd_mlp,
        "sgd_lin": exp1_sgd_lin, "gd_lin": exp1_gd_lin,
    }
    for name, m in results["exp1"].items():
        print(f"  {name:10s} | Steps={m['total_steps']:4d} | Val MSE={m['final_val_mse']:.5f} | Val Acc={m['final_val_acc']*100:6.2f}% | Time={m['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Experiment 2: Formulation A (One-Hot 10D) vs Formulation B (Scalar 1D)
    # -------------------------------------------------------------------------
    print("\n--- Experiment 2: Formulation A (One-Hot 10D) vs Formulation B (Scalar 1D) [50k Train, 15 Epochs] ---")
    _, exp2_lin_oh = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 10], batch_size=64, epochs=15, lr=0.1, formulation="onehot", seed=42
    )
    _, exp2_lin_sc = train_numpy_mlp(
        data["X_train"], data["Y_train_sc"], data["y_train"],
        data["X_val"], data["Y_val_sc"], data["y_val"],
        [784, 1], batch_size=64, epochs=15, lr=0.005, formulation="scalar", seed=42
    )
    _, exp2_mlp_oh = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 10], activation="relu", batch_size=64, epochs=15, lr=0.2, formulation="onehot", seed=42
    )
    _, exp2_mlp_sc = train_numpy_mlp(
        data["X_train"], data["Y_train_sc"], data["y_train"],
        data["X_val"], data["Y_val_sc"], data["y_val"],
        [784, 128, 1], activation="relu", batch_size=64, epochs=15, lr=0.005, formulation="scalar", seed=42
    )
    results["exp2"] = {
        "lin_oh": exp2_lin_oh, "lin_sc": exp2_lin_sc,
        "mlp_oh": exp2_mlp_oh, "mlp_sc": exp2_mlp_sc,
    }
    for name, m in results["exp2"].items():
        print(f"  {name:10s} | Val MSE={m['final_val_mse']:.5f} | Val Acc={m['final_val_acc']*100:6.2f}% | Time={m['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Experiment 3: Depth (0, 1, 2 Hidden), ReLU vs Tanh & Learning Rate Sweep
    # -------------------------------------------------------------------------
    print("\n--- Experiment 3: Network Depth, ReLU vs Tanh & Learning Rate Exploration [50k Train] ---")
    m_0lin, exp3_0lin = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 10], batch_size=64, epochs=18, lr=0.1, seed=42
    )
    m_1relu, exp3_1relu = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 10], activation="relu", batch_size=64, epochs=18, lr=0.2, seed=42
    )
    _, exp3_1tanh = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 10], activation="tanh", batch_size=64, epochs=18, lr=0.2, seed=42
    )
    _, exp3_2relu = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 64, 10], activation="relu", batch_size=64, epochs=18, lr=0.2, seed=42
    )
    _, exp3_2tanh = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 64, 10], activation="tanh", batch_size=64, epochs=18, lr=0.2, seed=42
    )

    lr_sweep = []
    for alpha in [0.01, 0.05, 0.2, 0.5, 2.0]:
        _, m_lr = train_numpy_mlp(
            data["X_train"], data["Y_train_oh"], data["y_train"],
            data["X_val"], data["Y_val_oh"], data["y_val"],
            [784, 128, 64, 10], activation="relu", batch_size=64, epochs=10, lr=alpha, seed=42
        )
        m_lr["lr"] = alpha
        lr_sweep.append(m_lr)
        print(f"  LR={alpha:5.2f} | Best Val Acc={m_lr['best_val_acc']*100:6.2f}% | Final Val MSE={m_lr['final_val_mse']:.5f} | Diverged={m_lr['diverged']}")

    results["exp3"] = {
        "arch_0_lin": exp3_0lin,
        "arch_1_relu": exp3_1relu,
        "arch_1_tanh": exp3_1tanh,
        "arch_2_relu": exp3_2relu,
        "arch_2_tanh": exp3_2tanh,
        "lr_sweep": lr_sweep,
    }
    for name in ["arch_0_lin", "arch_1_relu", "arch_1_tanh", "arch_2_relu", "arch_2_tanh"]:
        m = results["exp3"][name]
        print(f"  {name:12s} | Val MSE={m['final_val_mse']:.5f} | Best Val Acc={m['best_val_acc']*100:6.2f}% | Time={m['elapsed_s']:.2f}s")

    # -------------------------------------------------------------------------
    # Experiment 4: Regularization / Weight Decay Sweep
    # -------------------------------------------------------------------------
    print("\n--- Experiment 4: L2 Weight Decay Regularization [784, 128, 64, 10] ---")
    wd_sweep = []
    for wd in [0.0, 1e-4, 5e-4, 1e-3, 5e-3]:
        _, m_wd = train_numpy_mlp(
            data["X_train"], data["Y_train_oh"], data["y_train"],
            data["X_val"], data["Y_val_oh"], data["y_val"],
            [784, 128, 64, 10], activation="relu", batch_size=64, epochs=15, lr=0.2, weight_decay=wd, seed=42
        )
        m_wd["weight_decay"] = wd
        m_wd["gen_gap_acc"] = m_wd["final_train_acc"] - m_wd["final_val_acc"]
        wd_sweep.append(m_wd)
        print(f"  lambda={wd:.0e} | Train Acc={m_wd['final_train_acc']*100:6.2f}% | Val Acc={m_wd['final_val_acc']*100:6.2f}% | "
              f"Gap={m_wd['gen_gap_acc']*100:+5.2f}% | ||W||_F={m_wd['weight_norm']:.2f}")
    results["exp4"] = {"wd_sweep": wd_sweep}

    # Pick best validation weight decay for bonus & final test model
    best_wd_entry = max(wd_sweep, key=lambda e: e["best_val_acc"])
    best_wd = best_wd_entry["weight_decay"]

    # -------------------------------------------------------------------------
    # Experiment 5 (Bonus): NumPy vs PyTorch, Closed-Form Ridge, Momentum+Cosine
    # -------------------------------------------------------------------------
    print("\n--- Experiment 5 (Bonus): Method Comparison & Creative Upgrades ---")
    _, exp5_np = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 64, 10], activation="relu", batch_size=64, epochs=12, lr=0.2, weight_decay=1e-4, seed=42
    )
    exp5_pt = train_pytorch_mlp_parity(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 64, 10], batch_size=64, epochs=12, lr=0.2, weight_decay=1e-4, seed=42
    )
    W_ridge, b_ridge, ridge_val_mse, ridge_val_acc, ridge_time = solve_closed_form_ridge(
        data["X_train"], data["Y_train_oh"], data["X_val"], data["Y_val_oh"], data["y_val"], weight_decay=1e-4
    )
    m_best_mlp, exp5_mom_cos = train_numpy_mlp(
        data["X_train"], data["Y_train_oh"], data["y_train"],
        data["X_val"], data["Y_val_oh"], data["y_val"],
        [784, 128, 64, 10], activation="relu", batch_size=64, epochs=20, lr=0.15,
        weight_decay=best_wd, momentum=0.9, cosine_lr=True, seed=42
    )
    results["exp5"] = {
        "numpy_vanilla": exp5_np,
        "pytorch_vanilla": exp5_pt,
        "closed_form_ridge": {
            "val_mse": ridge_val_mse, "val_acc": ridge_val_acc, "elapsed_s": ridge_time
        },
        "numpy_momentum_cosine": exp5_mom_cos,
        "selected_weight_decay": best_wd,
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
    test_0_mse, test_0_acc, _, _ = m_0lin.evaluate(data["X_test"], data["Y_test_oh"], data["y_test"], "onehot")
    test_1_mse, test_1_acc, _, _ = m_1relu.evaluate(data["X_test"], data["Y_test_oh"], data["y_test"], "onehot")
    test_best_mse, test_best_acc, test_best_preds, _ = m_best_mlp.evaluate(data["X_test"], data["Y_test_oh"], data["y_test"], "onehot")

    Y_test_ridge = data["X_test"].astype(np.float64) @ W_ridge + b_ridge
    test_ridge_mse = float(np.mean((Y_test_ridge - data["Y_test_oh"]) ** 2))
    test_ridge_acc = float(np.mean(np.argmax(Y_test_ridge, axis=1) == data["y_test"]))

    cm_test, per_class_test = compute_confusion_and_f1(data["y_test"], test_best_preds)
    results["final_test"] = {
        "linear_sgd": {"test_mse": test_0_mse, "test_acc": test_0_acc},
        "linear_ridge": {"test_mse": test_ridge_mse, "test_acc": test_ridge_acc},
        "mlp_1hidden_relu": {"test_mse": test_1_mse, "test_acc": test_1_acc},
        "best_mlp": {
            "test_mse": test_best_mse,
            "test_acc": test_best_acc,
            "confusion_matrix": cm_test.tolist(),
            "per_class": per_class_test,
        },
    }
    print(f"  0-Layer Linear SGD   [784,10]        | Test MSE={test_0_mse:.5f} | Test Acc={test_0_acc*100:6.2f}%")
    print(f"  0-Layer Ridge Exact  [784,10]        | Test MSE={test_ridge_mse:.5f} | Test Acc={test_ridge_acc*100:6.2f}%")
    print(f"  1-Layer ReLU MLP     [784,128,10]    | Test MSE={test_1_mse:.5f} | Test Acc={test_1_acc*100:6.2f}%")
    print(f"  2-Layer Mom.+Cosine  [784,128,64,10] | Test MSE={test_best_mse:.5f} | Test Acc={test_best_acc*100:6.2f}%")

    if save_artifacts:
        with open(results_path, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2)
        generate_figures(results, cm_test, W_ridge, fig_dir)
        print(f"\nSaved metrics JSON to {results_path} and 3 diagnostic figures in {fig_dir}")

    print("\nProblem 6 Complete.")


if __name__ == "__main__":
    main()
