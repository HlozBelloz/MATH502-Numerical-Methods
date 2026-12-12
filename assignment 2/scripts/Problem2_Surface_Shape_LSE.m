%% MATH502: Numerical Methods - Assignment 2
% Problem 2: Photometric Stereo Surface Shape LSE Solver
% Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
% German University in Cairo (GUC)
%
% Implemented strictly from first principles using for/while loops and if conditions.
% No built-in linear solvers (\, inv, lu, chol, eig) are used.

clear; clc; close all;

fprintf('========================================================================\n');
fprintf('Problem 2: Surface Shape Photometric Stereo LSE Analysis\n');
fprintf('Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)\n');
fprintf('========================================================================\n\n');

%% System Definition: A * x = b
A = [ 0.2425,  0.0000, -0.9701;
      0.0000,  0.2425, -0.9701;
     -0.2357, -0.2357, -0.9428 ];

b = [247.0; 248.0; 239.0];
n = 3;

%% ========================================================================
%  PART (a): Gauss Elimination (With Partial Pivoting & Naive Verification)
%  ========================================================================
fprintf('--- PART (a): Gauss Elimination (From First Principles) ---\n');

% Form Augmented Matrix [A | b] via nested loops
Aug = zeros(n, n + 1);
for i = 1:n
    for j = 1:n
        Aug(i, j) = A(i, j);
    end
    Aug(i, n + 1) = b(i);
end

% Forward Elimination with Partial Pivoting
for p = 1:(n - 1)
    max_val = abs(Aug(p, p));
    pivot_row = p;
    for r = (p + 1):n
        if abs(Aug(r, p)) > max_val
            max_val = abs(Aug(r, p));
            pivot_row = r;
        end
    end
    
    if max_val < 1e-15
        error('Matrix is singular to working precision.');
    end
    
    % Swap rows if needed
    if pivot_row ~= p
        for col = p:(n + 1)
            tmp = Aug(p, col);
            Aug(p, col) = Aug(pivot_row, col);
            Aug(pivot_row, col) = tmp;
        end
    end
    
    % Eliminate below pivot
    for r = (p + 1):n
        factor = Aug(r, p) / Aug(p, p);
        for col = p:(n + 1)
            Aug(r, col) = Aug(r, col) - factor * Aug(p, col);
        end
    end
end

fprintf('Upper-Triangular Augmented Matrix [U | c] after Elimination:\n');
for i = 1:n
    fprintf('  [%10.6f  %10.6f  %10.6f  |  %12.6f]\n', ...
        Aug(i, 1), Aug(i, 2), Aug(i, 3), Aug(i, 4));
end

% Back Substitution
x_gauss = zeros(n, 1);
for i = n:-1:1
    s = 0.0;
    for j = (i + 1):n
        s = s + Aug(i, j) * x_gauss(j);
    end
    x_gauss(i) = (Aug(i, n + 1) - s) / Aug(i, i);
end

% Residual verification ||A*x - b||_inf via loop
max_res_gauss = 0.0;
for i = 1:n
    row_sum = 0.0;
    for j = 1:n
        row_sum = row_sum + A(i, j) * x_gauss(j);
    end
    res_i = abs(row_sum - b(i));
    if res_i > max_res_gauss
        max_res_gauss = res_i;
    end
end

fprintf('\nGauss Elimination Solution:\n');
fprintf('  x1 = %15.10f\n  x2 = %15.10f\n  x3 = %15.10f\n', ...
    x_gauss(1), x_gauss(2), x_gauss(3));
fprintf('  Infinity-norm residual ||A*x - b||_inf = %.3e\n\n', max_res_gauss);

%% ========================================================================
%  PART (b): Cholesky Factorization Applicability & Justification
%  ========================================================================
fprintf('--- PART (b): Cholesky Factorization (Feasibility Check) ---\n');

% Condition 1: Symmetry check A == A^T
is_symmetric = true;
max_asym = 0.0;
for i = 1:n
    for j = (i + 1):n
        diff_ij = abs(A(i, j) - A(j, i));
        if diff_ij > max_asym
            max_asym = diff_ij;
        end
        if diff_ij > 1e-12
            is_symmetric = false;
        end
    end
end

% Condition 2: Positive diagonal & Leading Principal Minors check
minor1 = A(1, 1);
minor2 = A(1, 1) * A(2, 2) - A(1, 2) * A(2, 1);
% 3x3 determinant from scratch (cofactor expansion along row 1)
det_A = A(1, 1) * (A(2, 2) * A(3, 3) - A(2, 3) * A(3, 2)) ...
      - A(1, 2) * (A(2, 1) * A(3, 3) - A(2, 3) * A(3, 1)) ...
      + A(1, 3) * (A(2, 1) * A(3, 2) - A(2, 2) * A(3, 1));

is_pos_def = is_symmetric && (minor1 > 0) && (minor2 > 0) && (det_A > 0) && (A(3, 3) > 0);

fprintf('  Symmetry Check (A == A^T):       %d (max |a_ij - a_ji| = %.4f)\n', is_symmetric, max_asym);
fprintf('  Diagonal Check (a_ii > 0):       a_11 = %.4f, a_22 = %.4f, a_33 = %.4f (< 0 FAILS!)\n', ...
    A(1, 1), A(2, 2), A(3, 3));
fprintf('  Leading Principal Minors:        Delta_1 = %.6f, Delta_2 = %.6f, Delta_3 = %.6f (< 0 FAILS!)\n', ...
    minor1, minor2, det_A);

if ~is_pos_def
    fprintf('  CONCLUSION: Cholesky factorization (A = L*L^T) CANNOT be utilized directly on A!\n');
    fprintf('  JUSTIFICATION:\n');
    fprintf('    1. Matrix A is NOT symmetric: a_13 = -0.9701 != a_31 = -0.2357 and a_23 != a_32.\n');
    fprintf('    2. Matrix A is NOT positive definite: diagonal entry a_33 = -0.9428 < 0 and det(A) = -0.166339 < 0,\n');
    fprintf('       which would require taking the square root of a negative value for l_33.\n\n');
end

%% ========================================================================
%  PART (c): Doolittle LU Factorization (A = L * U From First Principles)
%  ========================================================================
fprintf('--- PART (c): Doolittle LU Factorization (A = L * U) ---\n');

L = zeros(n, n);
U = zeros(n, n);
for i = 1:n
    L(i, i) = 1.0;
end

for i = 1:n
    % Compute row i of U
    for k = i:n
        s = 0.0;
        for j = 1:(i - 1)
            s = s + L(i, j) * U(j, k);
        end
        U(i, k) = A(i, k) - s;
    end
    
    % Compute column i of L
    for k = (i + 1):n
        s = 0.0;
        for j = 1:(i - 1)
            s = s + L(k, j) * U(j, i);
        end
        L(k, i) = (A(k, i) - s) / U(i, i);
    end
end

fprintf('Lower-Triangular Matrix L:\n');
for i = 1:n
    fprintf('  [%10.6f  %10.6f  %10.6f]\n', L(i, 1), L(i, 2), L(i, 3));
end
fprintf('Upper-Triangular Matrix U:\n');
for i = 1:n
    fprintf('  [%10.6f  %10.6f  %10.6f]\n', U(i, 1), U(i, 2), U(i, 3));
end

% Forward Substitution: L * y = b
y_lu = zeros(n, 1);
for i = 1:n
    s = 0.0;
    for j = 1:(i - 1)
        s = s + L(i, j) * y_lu(j);
    end
    y_lu(i) = (b(i) - s) / L(i, i);
end

% Backward Substitution: U * x = y
x_lu = zeros(n, 1);
for i = n:-1:1
    s = 0.0;
    for j = (i + 1):n
        s = s + U(i, j) * x_lu(j);
    end
    x_lu(i) = (y_lu(i) - s) / U(i, i);
end

fprintf('\nIntermediate Forward-Substitution Vector y (L*y = b):\n');
fprintf('  y = [%.6f, %.6f, %.6f]^T\n', y_lu(1), y_lu(2), y_lu(3));
fprintf('LU Factorization Solution:\n');
fprintf('  x1 = %15.10f\n  x2 = %15.10f\n  x3 = %15.10f\n\n', ...
    x_lu(1), x_lu(2), x_lu(3));

%% ========================================================================
%  PART (d): Iterative Jacobi Method (X^(0) = [0, 0, 0]^T)
%  ========================================================================
fprintf('--- PART (d): Iterative Jacobi Method (Initial X = {0, 0, 0}) ---\n');

% Diagonal dominance check
diag_dom = true;
for i = 1:n
    off_sum = 0.0;
    for j = 1:n
        if j ~= i
            off_sum = off_sum + abs(A(i, j));
        end
    end
    if abs(A(i, i)) <= off_sum
        diag_dom = false;
    end
    fprintf('  Row %d: |a_%d%d| = %.4f vs sum_{j!=%d} |a_%dj| = %.4f\n', ...
        i, i, i, abs(A(i, i)), i, i, off_sum);
end

% Spectral radius of T_J = -D^(-1)*(L_strict + U_strict):
% Analytical eigenvalues of T_J: lambda_1 = 0, lambda_{2,3} = +/- i * sqrt(2*alpha*beta)
alpha_val = (-A(1, 3)) / A(1, 1);          % 0.9701 / 0.2425 = 4.00041237
beta_val  = (-A(3, 1)) / (-A(3, 3));       % 0.2357 / 0.9428 = 0.25000000
rho_J     = sqrt(2.0 * alpha_val * beta_val);
fprintf('  Spectral Radius rho(T_J) = sqrt(2 * %.6f * %.6f) = %.6f (> 1 => DIVERGES!)\n\n', ...
    alpha_val, beta_val, rho_J);

max_iter = 20;
x_jac = zeros(n, 1);
err_jac_hist = zeros(max_iter + 1, 1);
err_jac_hist(1) = max(abs(x_jac - x_gauss));

fprintf('%-6s %-16s %-16s %-16s %-16s\n', 'Iter', 'x1^(k)', 'x2^(k)', 'x3^(k)', '||e^(k)||_inf');
fprintf('--------------------------------------------------------------------------------\n');
fprintf('%-6d %-16.6f %-16.6f %-16.6f %-16.4e\n', 0, x_jac(1), x_jac(2), x_jac(3), err_jac_hist(1));

for k = 1:max_iter
    x_new = zeros(n, 1);
    for i = 1:n
        sigma = 0.0;
        for j = 1:n
            if j ~= i
                sigma = sigma + A(i, j) * x_jac(j);
            end
        end
        x_new(i) = (b(i) - sigma) / A(i, i);
    end
    x_jac = x_new;
    
    % Compute error infinity norm
    max_e = 0.0;
    for i = 1:n
        if abs(x_jac(i) - x_gauss(i)) > max_e
            max_e = abs(x_jac(i) - x_gauss(i));
        end
    end
    err_jac_hist(k + 1) = max_e;
    
    if k <= 8 || k == max_iter
        fprintf('%-6d %-16.4f %-16.4f %-16.4f %-16.4e\n', ...
            k, x_jac(1), x_jac(2), x_jac(3), max_e);
    end
end
fprintf('  CONCLUSION: Jacobi method CANNOT solve this system because rho(T_J) = %.6f > 1.\n\n', rho_J);

%% ========================================================================
%  PART (e): Iterative Gauss-Seidel Method (X^(0) = [0, 0, 0]^T)
%  ========================================================================
fprintf('--- PART (e): Iterative Gauss-Seidel Method (Initial X = {0, 0, 0}) ---\n');

% Spectral radius of T_GS = -(D + L_strict)^(-1) * U_strict:
% Nonzero eigenvalue: lambda = -2 * alpha * beta = -2.00020619
rho_GS = 2.0 * alpha_val * beta_val;
fprintf('  Spectral Radius rho(T_GS) = 2 * %.6f * %.6f = %.6f (> 1 => DIVERGES FASTER!)\n\n', ...
    alpha_val, beta_val, rho_GS);

x_gs = zeros(n, 1);
err_gs_hist = zeros(max_iter + 1, 1);
err_gs_hist(1) = max(abs(x_gs - x_gauss));

fprintf('%-6s %-16s %-16s %-16s %-16s\n', 'Iter', 'x1^(k)', 'x2^(k)', 'x3^(k)', '||e^(k)||_inf');
fprintf('--------------------------------------------------------------------------------\n');
fprintf('%-6d %-16.6f %-16.6f %-16.6f %-16.4e\n', 0, x_gs(1), x_gs(2), x_gs(3), err_gs_hist(1));

for k = 1:max_iter
    for i = 1:n
        sigma = 0.0;
        for j = 1:n
            if j ~= i
                sigma = sigma + A(i, j) * x_gs(j);
            end
        end
        x_gs(i) = (b(i) - sigma) / A(i, i);
    end
    
    max_e = 0.0;
    for i = 1:n
        if abs(x_gs(i) - x_gauss(i)) > max_e
            max_e = abs(x_gs(i) - x_gauss(i));
        end
    end
    err_gs_hist(k + 1) = max_e;
    
    if k <= 8 || k == max_iter
        fprintf('%-6d %-16.4f %-16.4f %-16.4f %-16.4e\n', ...
            k, x_gs(1), x_gs(2), x_gs(3), max_e);
    end
end
fprintf('  CONCLUSION: Gauss-Seidel method CANNOT solve this system because rho(T_GS) = %.6f > 1.\n', rho_GS);
fprintf('  Moreover, column 3 dominates every row (|-0.9701| > 0.2425 and |-0.9428| > 0.4714),\n');
fprintf('  so NO row permutation can make A diagonally dominant or render rho < 1.\n\n');

%% Visualization of Iterative Divergence vs Exact Solution
figure('Name', 'Problem 2: Photometric Stereo LSE', 'Position', [100, 100, 1050, 420], 'Color', 'w');
iters = (0:max_iter)';

subplot(1, 2, 1);
semilogy(iters, err_jac_hist, 'b-o', 'LineWidth', 1.6, 'MarkerSize', 5); hold on;
semilogy(iters, err_gs_hist, 'r-s', 'LineWidth', 1.6, 'MarkerSize', 5);
semilogy(iters, err_jac_hist(1) * (rho_J .^ iters), 'b--', 'LineWidth', 1.1);
semilogy(iters, err_gs_hist(1) * (rho_GS .^ iters), 'r--', 'LineWidth', 1.1);
grid on;
xlabel('Iteration k');
ylabel('Infinity-Norm Error ||x^{(k)} - x^*||_\infty');
title('Exponential Divergence of Jacobi & Gauss-Seidel');
legend('Jacobi ||e^{(k)}||_\infty', 'Gauss-Seidel ||e^{(k)}||_\infty', ...
       'Asymptotic \rho(T_J)^k = 1.4143^k', 'Asymptotic \rho(T_{GS})^k = 2.0002^k', ...
       'Location', 'northwest');

subplot(1, 2, 2);
bar_vals = [x_gauss, x_lu];
b_plot = bar(bar_vals);
b_plot(1).FaceColor = [0.12, 0.23, 0.54];
b_plot(2).FaceColor = [0.05, 0.58, 0.53];
set(gca, 'XTickLabel', {'x_1', 'x_2', 'x_3'});
grid on;
ylabel('Solution Component Value');
title('Consistent Direct Solvers: Gauss vs LU');
legend('Gauss Elimination', 'Doolittle LU', 'Location', 'southwest');

fprintf('Problem 2 Complete.\n');
