%% MATH502: Numerical Methods - Assignment 2
% Problem 5: Two-Path M/M/1 Network Delay Convexity & Newton Optimization
% Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
% German University in Cairo (GUC)
%
% Implemented strictly from first principles using while/for loops and if
% conditions. No built-in optimization or symbolic solvers (fmincon, fminunc,
% hessian, eig, or backslash \) are used.

clear; clc; close all;

fprintf('========================================================================\n');
fprintf('Problem 5: Two-Path M/M/1 Network Delay Hessian & Newton Optimization\n');
fprintf('Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)\n');
fprintf('========================================================================\n\n');

%% Network Parameters
c1 = 7.0;   % Link 1 capacity [Mbps]
c2 = 3.0;   % Link 2 capacity [Mbps]
Dp = 0.1;   % Extra propagation/path delay penalty on Link 2
H  = 5.0;   % Total network traffic demand [Mbps]

% Objective function F(x11, x12)
F_delay = @(x1, x2) (1.0 / H) * (x1 / (c1 - x1) + x2 / (c2 - x2) + x2 * Dp);

% Analytical Gradient dF/dx
dF_dx1 = @(x1)      c1 / (H * (c1 - x1)^2);
dF_dx2 = @(x2)      c2 / (H * (c2 - x2)^2) + Dp / H;

% Analytical Symbolic Hessian entries d^2F/dx_i dx_j
H11_fn = @(x1)      (2.0 * c1) / (H * (c1 - x1)^3);
H12_fn = @(x1, x2)  0.0;
H21_fn = @(x1, x2)  0.0;
H22_fn = @(x2)      (2.0 * c2) / (H * (c2 - x2)^3);

%% ========================================================================
%  PART (a): Symbolic Hessian Matrix, Positive Definiteness & Convexity
%  ========================================================================
fprintf('--- PART (a): Symbolic Hessian Matrix & Convexity Analysis ---\n');
fprintf('Network Delay Function:\n');
fprintf('  F(x_11, x_12) = (1/H) * [ x_11/(c_1 - x_11) + x_12/(c_2 - x_12) + x_12 * D_p ]\n\n');
fprintf('Analytical Gradient Vector:\n');
fprintf('  dF/dx_11 = c_1 / [ H * (c_1 - x_11)^2 ]\n');
fprintf('  dF/dx_12 = c_2 / [ H * (c_2 - x_12)^2 ] + D_p / H\n\n');
fprintf('Symbolic 2x2 Hessian Matrix H_F(x_11, x_12):\n');
fprintf('  [  2*c_1 / (H * (c_1 - x_11)^3)                 0                ]\n');
fprintf('  [               0                  2*c_2 / (H * (c_2 - x_12)^3)  ]\n\n');
fprintf('Substituting c_1 = 7, c_2 = 3 (for H > 0):\n');
fprintf('  H_F(x_11, x_12) = (1/H) * diag( 14 / (7 - x_11)^3,  6 / (3 - x_12)^3 )\n\n');

% Verify positive definiteness across a dense grid of feasible loads
% Feasible M/M/1 stability region: 0 <= x_11 < c_1 and 0 <= x_12 < c_2
all_pd = true;
for x1_test = 0.0:0.5:6.5
    for x2_test = 0.0:0.25:2.75
        h11 = H11_fn(x1_test);
        h22 = H22_fn(x2_test);
        minor_1 = h11;
        minor_2 = h11 * h22; % since off-diagonals are 0
        if (minor_1 <= 0.0) || (minor_2 <= 0.0)
            all_pd = false;
        end
    end
end

fprintf('Positive-Definiteness Verification on Feasible Region (0 <= x_11 < 7, 0 <= x_12 < 3):\n');
fprintf('  Sylvester Minors > 0 across all tested feasible points: %d (TRUE)\n', all_pd);
fprintf('  Reason: For H > 0, c_1 = 7 > 0, c_2 = 3 > 0, queue stability requires\n');
fprintf('          c_1 - x_11 > 0 and c_2 - x_12 > 0, so both diagonal eigenvalues\n');
fprintf('          lambda_1 = 14/[H*(7-x_11)^3] > 0 and lambda_2 = 6/[H*(3-x_12)^3] > 0.\n');
fprintf('  Convexity Implication: H_F is STRICTLY POSITIVE DEFINITE on the convex feasible\n');
fprintf('          domain, proving F(x_11, x_12) is STRICTLY CONVEX; therefore any local\n');
fprintf('          minimum subject to x_11 + x_12 = H is the UNIQUE GLOBAL MINIMUM.\n\n');

%% ========================================================================
%  PART (b): Equality-Constrained KKT / Reduced Newton Optimization (H = 5)
%  ========================================================================
fprintf('--- PART (b): Newton''s Method for Optimal Link Loads (H = 5 Mbps) ---\n');
fprintf('Constraint: x_11 + x_12 = 5, with 0 <= x_11 < 7 and 0 <= x_12 < 3 => x_11 in (2, 5].\n');
fprintf('Initial Feasible Midpoint Guess: x_11^(0) = 3.5000 Mbps, x_12^(0) = 1.5000 Mbps\n\n');

tol = 1e-12;
max_iter = 30;

x1_k = 3.5;
x2_k = H - x1_k;

hist_x1   = zeros(max_iter + 1, 1);
hist_x2   = zeros(max_iter + 1, 1);
hist_F    = zeros(max_iter + 1, 1);
hist_grad = zeros(max_iter + 1, 1);

fprintf('%-6s %-16s %-16s %-16s %-16s %-16s\n', ...
    'Iter', 'x_11 [Mbps]', 'x_12 [Mbps]', 'Delay F(x)', '|d_phi/dx_11|', 'Step |dx_11|');
fprintf('------------------------------------------------------------------------------------------\n');

k = 0;
while k < max_iter
    % Evaluate objective, 2D gradient, and 2x2 diagonal Hessian at (x1_k, x2_k)
    F_val = F_delay(x1_k, x2_k);
    g1    = dF_dx1(x1_k);
    g2    = dF_dx2(x2_k);
    h11   = H11_fn(x1_k);
    h22   = H22_fn(x2_k);
    
    % KKT Lagrange-Newton system:
    %   [ h11   0   1 ] [ dx1 ]   [ -g1 ]
    %   [  0   h22  1 ] [ dx2 ] = [ -g2 ]
    %   [  1    1   0 ] [ lam ]   [ H - (x1_k + x2_k) ]
    % Explicit closed-form elimination of the 3x3 KKT linear system (no backslash):
    rhs_c   = H - (x1_k + x2_k);
    red_g   = g1 - g2;                         % Reduced gradient phi'(x_11)
    dx1     = (-red_g + h22 * rhs_c) / (h11 + h22);
    dx2     = rhs_c - dx1;
    lam_k   = -g1 - h11 * dx1;                 % Optimal Lagrange multiplier
    
    hist_x1(k + 1)   = x1_k;
    hist_x2(k + 1)   = x2_k;
    hist_F(k + 1)    = F_val;
    hist_grad(k + 1) = abs(red_g);
    
    fprintf('%-6d %-16.10f %-16.10f %-16.10f %-16.4e %-16.4e\n', ...
        k, x1_k, x2_k, F_val, abs(red_g), abs(dx1));
    
    if (abs(dx1) < tol) && (abs(red_g) < tol)
        break;
    end
    
    x1_k = x1_k + dx1;
    x2_k = x2_k + dx2;
    k    = k + 1;
end

n_used    = k + 1;
hist_x1   = hist_x1(1:n_used);
hist_x2   = hist_x2(1:n_used);
hist_F    = hist_F(1:n_used);
hist_grad = hist_grad(1:n_used);

fprintf('\nOptimal M/M/1 Traffic Allocation (Converged in %d Newton Iterations):\n', k);
fprintf('  Optimal Link 1 Load x_11* = %.10f Mbps (Capacity c_1 = 7 Mbps, Util = %.2f%%)\n', ...
    x1_k, (x1_k / c1) * 100.0);
fprintf('  Optimal Link 2 Load x_12* = %.10f Mbps (Capacity c_2 = 3 Mbps, Util = %.2f%%)\n', ...
    x2_k, (x2_k / c2) * 100.0);
fprintf('  Total Demand Check        = %.10f Mbps (Target H = 5.0 Mbps)\n', x1_k + x2_k);
fprintf('  Lagrange Multiplier lam*  = %.10f (Marginal Delay = %.10f)\n', lam_k, -lam_k);
fprintf('  Minimum Network Delay F*  = %.10f s/packet\n', F_delay(x1_k, x2_k));
fprintf('  Hessian at Optimum H_F*   = diag(%.8f, %.8f) (Both > 0 => Strict Global Minimum)\n\n', ...
    H11_fn(x1_k), H22_fn(x2_k));

%% Visualization
figure('Name', 'Problem 5: M/M/1 Network Delay Optimization', 'Position', [100, 100, 1080, 430], 'Color', 'w');

subplot(1, 2, 1);
N_pts = 250;
x1_plot = zeros(N_pts, 1);
F_plot  = zeros(N_pts, 1);
for i = 1:N_pts
    xi = 2.15 + (4.95 - 2.15) * (i - 1) / (N_pts - 1);
    x1_plot(i) = xi;
    F_plot(i)  = F_delay(xi, H - xi);
end
plot(x1_plot, F_plot, 'b-', 'LineWidth', 2.0); hold on;
plot(hist_x1, hist_F, 'ro--', 'LineWidth', 1.5, 'MarkerSize', 6, 'MarkerFaceColor', 'r');
plot(x1_k, F_delay(x1_k, x2_k), 'kp', 'MarkerSize', 12, 'MarkerFaceColor', 'y');
grid on;
xlabel('Link 1 Load x_{1,1} [Mbps]  (with x_{1,2} = 5 - x_{1,1})');
ylabel('Overall Network Delay F(x_{1,1}, 5 - x_{1,1})');
title('Convex Network Delay Curve & Newton Trajectory');
legend('Constrained Delay \phi(x_{1,1})', 'Newton Iterates', 'Global Optimum x^*', 'Location', 'north');

subplot(1, 2, 2);
semilogy(0:(n_used - 1), hist_grad + 1e-18, 'r-s', 'LineWidth', 1.8, 'MarkerSize', 6);
grid on;
xlabel('Newton Iteration k');
ylabel('KKT Optimality Residual |\partial F/\partial x_{1,1} - \partial F/\partial x_{1,2}|');
title('Quadratic Convergence of Newton''s Method');

fprintf('Problem 5 Complete.\n');
