%% MATH502: Numerical Methods - Assignment 2
% Problem 1: Smoothly Windowed Spectrum Envelope Derivatives
% Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
% German University in Cairo (GUC)
%
% Implemented strictly from first principles using explicit for loops and
% finite-difference stencils. No built-in differentiation functions (diff,
% gradient, or Symbolic Math Toolbox) are used.

clear; clc; close all;

fprintf('========================================================================\n');
fprintf('Problem 1: Spectrum Envelope Analytical & Finite-Difference Derivatives\n');
fprintf('Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)\n');
fprintf('========================================================================\n\n');

%% Envelope & Inner Argument Definitions: f(x) = ln(g(x)), 0 <= x <= 1
% g(x) = 50*x^2 + 3*sin(x) - exp(cos(x)) + pi^(2*x)
ln_pi = log(pi);

g   = @(x) 50.0 * x^2 + 3.0 * sin(x) - exp(cos(x)) + pi^(2.0 * x);
gp  = @(x) 100.0 * x + 3.0 * cos(x) + sin(x) * exp(cos(x)) + 2.0 * ln_pi * pi^(2.0 * x);
gpp = @(x) 100.0 - 3.0 * sin(x) + (cos(x) - (sin(x))^2) * exp(cos(x)) ...
           + 4.0 * (ln_pi^2) * pi^(2.0 * x);

f         = @(x) log(g(x));
fp_exact  = @(x) gp(x) / g(x);
fpp_exact = @(x) (gpp(x) * g(x) - (gp(x))^2) / ((g(x))^2);

%% Part (a): Analytical Derivatives f'(x), f''(x), f'(0.5), and f''(0.5)
fprintf('--- PART (a): Analytical Derivatives ---\n');
fprintf('Given: f(x) = ln(g(x)), where g(x) = 50*x^2 + 3*sin(x) - exp(cos(x)) + pi^(2*x)\n');
fprintf('  g''(x)  = 100*x + 3*cos(x) + sin(x)*exp(cos(x)) + 2*ln(pi)*pi^(2*x)\n');
fprintf('  g''''(x) = 100 - 3*sin(x) + (cos(x) - sin^2(x))*exp(cos(x)) + 4*(ln(pi))^2*pi^(2*x)\n');
fprintf('  f''(x)  = g''(x) / g(x)\n');
fprintf('  f''''(x) = [g''''(x)*g(x) - (g''(x))^2] / [g(x)]^2\n\n');

x_eval = 0.5;
g_val   = g(x_eval);
gp_val  = gp(x_eval);
gpp_val = gpp(x_eval);

fp_a  = fp_exact(x_eval);
fpp_a = fpp_exact(x_eval);

fprintf('At x = %.2f:\n', x_eval);
fprintf('  g(0.5)   = %.10f\n', g_val);
fprintf('  g''(0.5)  = %.10f\n', gp_val);
fprintf('  g''''(0.5) = %.10f\n', gpp_val);
fprintf('  f(0.5)   = %.10f\n', f(x_eval));
fprintf('  Analytical f''(0.5)  = %.10f\n', fp_a);
fprintf('  Analytical f''''(0.5) = %.10f\n\n', fpp_a);

%% Part (b): O(h^2) Three-Point Forward Difference with h = 0.05
fprintf('--- PART (b): O(h^2) Forward Difference Approximation (h = 0.05) ---\n');
h = 0.05;

% Formula: f'_fwd(x) = [-f(x + 2h) + 4*f(x + h) - 3*f(x)] / (2*h)
fprintf('Formula: f''_fwd(x) = [-f(x + 2h) + 4*f(x + h) - 3*f(x)] / (2h)\n');
fprintf('With h = 0.05: f''_fwd(x) = -10*f(x + 0.10) + 40*f(x + 0.05) - 30*f(x)\n\n');

f_x0  = f(x_eval);
f_xh  = f(x_eval + h);
f_x2h = f(x_eval + 2.0 * h);

fp_fwd_05 = (-f_x2h + 4.0 * f_xh - 3.0 * f_x0) / (2.0 * h);

fprintf('Stencil Evaluations at x = 0.50 (h = 0.05):\n');
fprintf('  f(0.50) = %.10f\n', f_x0);
fprintf('  f(0.55) = %.10f\n', f_xh);
fprintf('  f(0.60) = %.10f\n', f_x2h);
fprintf('  Numerical Forward O(h^2) f''(0.5) = %.10f\n\n', fp_fwd_05);

%% Part (c): O(h^2) Two-Point Centered Difference with h = 0.05
fprintf('--- PART (c): O(h^2) Centered Difference Approximation (h = 0.05) ---\n');
% Formula: f'_cen(x) = [f(x + h) - f(x - h)] / (2*h)
fprintf('Formula: f''_cen(x) = [f(x + h) - f(x - h)] / (2h)\n');
fprintf('With h = 0.05: f''_cen(x) = 10*f(x + 0.05) - 10*f(x - 0.05)\n\n');

f_xmh = f(x_eval - h);
fp_cen_05 = (f_xh - f_xmh) / (2.0 * h);

fprintf('Stencil Evaluations at x = 0.50 (h = 0.05):\n');
fprintf('  f(0.45) = %.10f\n', f_xmh);
fprintf('  f(0.55) = %.10f\n', f_xh);
fprintf('  Numerical Centered O(h^2) f''(0.5) = %.10f\n\n', fp_cen_05);

%% Part (d): Absolute Errors Comparison
fprintf('--- PART (d): Absolute Error Analysis at x = 0.5 ---\n');
err_fwd = abs(fp_a - fp_fwd_05);
err_cen = abs(fp_a - fp_cen_05);
rel_fwd = (err_fwd / abs(fp_a)) * 100.0;
rel_cen = (err_cen / abs(fp_a)) * 100.0;

fprintf('%-28s %-18s %-18s %-14s\n', 'Method', 'f''(0.5) Value', 'Abs Error', 'Rel Error (%)');
fprintf('--------------------------------------------------------------------------------\n');
fprintf('%-28s %-18.10f %-18s %-14s\n', 'Analytical Exact', fp_a, '0 (Reference)', '0.000000');
fprintf('%-28s %-18.10f %-18.10e %-14.6f\n', 'Forward Diff O(h^2)', fp_fwd_05, err_fwd, rel_fwd);
fprintf('%-28s %-18.10f %-18.10e %-14.6f\n\n', 'Centered Diff O(h^2)', fp_cen_05, err_cen, rel_cen);

%% Discrete Grid Profile Across Real-Valued Band [0.20, 1.00] (h = 0.05)
% Note: g(0) = 1 - e = -1.7183 < 0, and g(x) > 0 for x > 0.135824.
% Starting at x = 0.20 ensures x - h = 0.15 > 0.135824 so all stencil nodes are real.
x_start = 0.20;
N_grid  = 17; % x = 0.20, 0.25, ..., 1.00
x_grid = zeros(N_grid, 1);
f_grid = zeros(N_grid, 1);
fp_ex_grid  = zeros(N_grid, 1);
fpp_ex_grid = zeros(N_grid, 1);
fp_fwd_grid = zeros(N_grid, 1);
fp_cen_grid = zeros(N_grid, 1);

for i = 1:N_grid
    xi = x_start + (i - 1) * h;
    x_grid(i) = xi;
    f_grid(i) = f(xi);
    fp_ex_grid(i)  = fp_exact(xi);
    fpp_ex_grid(i) = fpp_exact(xi);
    
    % Evaluate continuous O(h^2) stencils at each normalized frequency xi
    fp_fwd_grid(i) = (-f(xi + 2.0 * h) + 4.0 * f(xi + h) - 3.0 * f(xi)) / (2.0 * h);
    fp_cen_grid(i) = (f(xi + h) - f(xi - h)) / (2.0 * h);
end

fprintf('Real-Valued Domain Note: g(x) > 0 for x > 0.135824 (stencil valid on [0.20, 1.00]).\n');
fprintf('Grid Sample Verification (x in [0.20, 1.00], step h = 0.05):\n');
fprintf('%-8s %-14s %-14s %-14s %-14s %-14s\n', ...
    'x', 'f''_exact(x)', 'f''_fwd(x)', 'f''_cen(x)', '|Err_fwd|', '|Err_cen|');
fprintf('------------------------------------------------------------------------------------\n');
for i = 1:2:N_grid
    fprintf('%-8.2f %-14.6f %-14.6f %-14.6f %-14.4e %-14.4e\n', ...
        x_grid(i), fp_ex_grid(i), fp_fwd_grid(i), fp_cen_grid(i), ...
        abs(fp_ex_grid(i) - fp_fwd_grid(i)), abs(fp_ex_grid(i) - fp_cen_grid(i)));
end

%% Visualization
figure('Name', 'Problem 1: Spectrum Envelope Derivatives', 'Position', [100, 100, 1100, 440], 'Color', 'w');

subplot(1, 2, 1);
plot(x_grid, f_grid, 'b-', 'LineWidth', 2.0); hold on;
plot(x_grid, fp_ex_grid, 'k-', 'LineWidth', 2.0);
plot(x_grid, fp_fwd_grid, 'ro--', 'LineWidth', 1.2, 'MarkerSize', 5);
plot(x_grid, fp_cen_grid, 'gs:', 'LineWidth', 1.4, 'MarkerSize', 5);
plot(x_eval, fp_a, 'kp', 'MarkerSize', 11, 'MarkerFaceColor', 'y');
grid on;
xlabel('Normalized Frequency x');
ylabel('Amplitude / Derivative Value');
title('Spectrum Envelope f(x) and First Derivative f''(x)');
legend('f(x) Envelope', 'Analytical f''(x)', 'Forward O(h^2)', 'Centered O(h^2)', ...
       'x = 0.5 Target', 'Location', 'best');

subplot(1, 2, 2);
err_fwd_vec = zeros(N_grid, 1);
err_cen_vec = zeros(N_grid, 1);
for i = 1:N_grid
    err_fwd_vec(i) = abs(fp_ex_grid(i) - fp_fwd_grid(i));
    err_cen_vec(i) = abs(fp_ex_grid(i) - fp_cen_grid(i));
end
semilogy(x_grid, err_fwd_vec, 'r-o', 'LineWidth', 1.6, 'MarkerSize', 5); hold on;
semilogy(x_grid, err_cen_vec, 'b-s', 'LineWidth', 1.6, 'MarkerSize', 5);
grid on;
xlabel('Normalized Frequency x');
ylabel('Absolute Error |f''_{exact}(x) - f''_{num}(x)|');
title('Pointwise Truncation Error Comparison (h = 0.05)');
legend('Forward O(h^2) Error', 'Centered O(h^2) Error', 'Location', 'best');

fprintf('\nProblem 1 Complete.\n');
