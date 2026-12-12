%% MATH502: Numerical Methods - Assignment 2
% Problem 4: Classical Fourth-Order Runge-Kutta (RK4) for Singular IVP
% Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
% German University in Cairo (GUC)
%
% Solves x' = x/t + t*sec(x/t), x(0) = 0, f(0,0) = 0 on [0, 1] with h = 2^(-7).
% Implemented strictly from first principles via a for-loop and if condition.
% No built-in ODE solvers (ode45, ode23) are used.

clear; clc; close all;

fprintf('========================================================================\n');
fprintf('Problem 4: Classical Fourth-Order Runge-Kutta (RK4) IVP Solver\n');
fprintf('Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)\n');
fprintf('========================================================================\n\n');

%% Part (a): Classical RK4 Integration on [0, 1] with h = 2^(-7)
h = 2.0^(-7);         % Exact binary step size = 1/128 = 0.0078125
t0 = 0.0;
x0 = 0.0;
t_final = 1.0;
N = round((t_final - t0) / h); % 128 steps

t_vec     = zeros(N + 1, 1);
x_rk4     = zeros(N + 1, 1);
x_exact   = zeros(N + 1, 1);
abs_error = zeros(N + 1, 1);

t_vec(1)   = t0;
x_rk4(1)   = x0;
x_exact(1) = 0.0;

for i = 1:N
    ti = t_vec(i);
    xi = x_rk4(i);
    
    % Classical RK4 stage slopes
    k1 = ivp_rhs(ti, xi);
    k2 = ivp_rhs(ti + 0.5 * h, xi + 0.5 * h * k1);
    k3 = ivp_rhs(ti + 0.5 * h, xi + 0.5 * h * k2);
    k4 = ivp_rhs(ti + h,       xi + h * k3);
    
    % RK4 weighted update
    x_rk4(i + 1)   = xi + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4);
    t_vec(i + 1)   = ti + h;
    x_exact(i + 1) = t_vec(i + 1) * asin(t_vec(i + 1));
    abs_error(i + 1) = abs(x_exact(i + 1) - x_rk4(i + 1));
end

fprintf('--- PART (a): Classical RK4 Numerical Solution Summary (h = 2^-7 = %.7f) ---\n', h);
fprintf('%-8s %-12s %-16s %-16s %-16s\n', 'Step', 't_i', 'x_RK4(t_i)', 'x_exact(t_i)', '|Abs Error|');
fprintf('------------------------------------------------------------------------\n');

checkpoints = [0, 1, 2, 16, 32, 64, 96, 112, 124, 126, 127, 128];
for idx = 1:length(checkpoints)
    s = checkpoints(idx);
    fprintf('%-8d %-12.7f %-16.10f %-16.10f %-16.4e\n', ...
        s, t_vec(s + 1), x_rk4(s + 1), x_exact(s + 1), abs_error(s + 1));
end

fprintf('\nFinal Endpoint Comparison at t = 1.0:\n');
fprintf('  RK4 Numerical Solution x_128 = %.10f\n', x_rk4(end));
fprintf('  Exact Solution pi/2          = %.10f\n', x_exact(end));
fprintf('  Endpoint Absolute Error      = %.6e\n\n', abs_error(end));

%% Part (b): Graphical Comparison & Boundary Singularity Discussion
fprintf('--- PART (b): Mathematical Singularity & Error Propagation Analysis ---\n');
fprintf('  1. Origin Non-Lipschitz Point (t = 0): Defining f(0,0) = 0 makes f continuous\n');
fprintf('     along x(t) = t*arcsin(t), but lim_{t->0} f(t, m*t) = m depends on ray slope m.\n');
fprintf('     On Step 1, k1 = 0 sends k2 to (h/2, 0), yielding x_1 = (5/6)*h^2 instead of h^2\n');
fprintf('     (an initial O(h^2) local error of h^2/6 = 1.017e-5 that grows linearly with t).\n');
fprintf('  2. Right-Endpoint Derivative Blow-Up (t -> 1^-): Exact derivative is\n');
fprintf('     x''(t) = arcsin(t) + t / sqrt(1 - t^2) -> +infinity as t -> 1^- because\n');
fprintf('     sec(x/t) = sec(arcsin(t)) -> sec(pi/2) = +infinity, causing sharp error growth near t = 1.\n\n');

figure('Name', 'Problem 4: Classical RK4 Singular IVP', 'Position', [100, 100, 1080, 430], 'Color', 'w');

subplot(1, 2, 1);
plot(t_vec, x_exact, 'k-', 'LineWidth', 2.2); hold on;
plot(t_vec(1:4:end), x_rk4(1:4:end), 'ro', 'LineWidth', 1.3, 'MarkerSize', 5);
plot(t_vec, x_rk4, 'b--', 'LineWidth', 1.4);
grid on;
xlabel('Time t');
ylabel('State x(t)');
title('Exact Solution x(t) = t arcsin(t) vs RK4 (h = 2^{-7})');
legend('Exact x(t) = t arcsin(t)', 'RK4 Sampled Nodes', 'RK4 Trajectory', 'Location', 'northwest');

subplot(1, 2, 2);
semilogy(t_vec(2:end), abs_error(2:end), 'r-', 'LineWidth', 1.8);
grid on;
xlabel('Time t');
ylabel('Absolute Error |x_{exact}(t) - x_{RK4}(t)|');
title('Pointwise RK4 Absolute Error Showing t=0 & t=1 Singularities');

fprintf('Problem 4 Complete.\n');

%% ========================================================================
%  First-Principles IVP Right-Hand Side with Removable Definition f(0,0)=0
%  ========================================================================
function val = ivp_rhs(t, x)
    if (t == 0.0) && (x == 0.0)
        val = 0.0;
    else
        ratio = x / t;
        val = ratio + t * (1.0 / cos(ratio));
    end
end
