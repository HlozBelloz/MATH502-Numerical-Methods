%% MATH502: Numerical Methods - Assignment 2
% Problem 3: Rectifier-Based Power Supply Capacitor ODE Solver
% Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
% German University in Cairo (GUC)
%
% Implemented strictly from first principles using explicit for loops and
% if conditions. No built-in ODE solvers (ode45, ode23, ode15s) are used.

clear; clc; close all;

fprintf('========================================================================\n');
fprintf('Problem 3: Rectifier Power Supply Capacitor ODE (Euler & RK2 Methods)\n');
fprintf('Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)\n');
fprintf('========================================================================\n\n');

%% Circuit & Step Parameters
C      = 150.0e-6;    % Capacitance [F]
t0     = 0.0;         % Initial time [s]
v0     = 0.0;         % Initial capacitor voltage [V]
t_end  = 0.00004;     % Target time [s]
h      = 0.00002;     % Step size [s]
N_step = round((t_end - t0) / h); % 2 steps

% Local helper function implemented via explicit conditional logic (below)
% dv/dt = (1 / 150e-6) * (-0.1 + max((|18*cos(120*pi*t)| - 2 - v)/0.04, 0))

%% Part (a): Explicit Euler's Method (h = 0.00002 s)
fprintf('--- PART (a): Euler''s Method (h = 0.00002 s, t_target = 0.00004 s) ---\n');
t_eul = zeros(N_step + 1, 1);
v_eul = zeros(N_step + 1, 1);
t_eul(1) = t0;
v_eul(1) = v0;

for i = 1:N_step
    ti = t_eul(i);
    vi = v_eul(i);
    k1 = rectifier_rhs(ti, vi, C);
    v_eul(i + 1) = vi + h * k1;
    t_eul(i + 1) = ti + h;
    
    fprintf('  Step %d (t: %.5f -> %.5f s):\n', i, ti, t_eul(i + 1));
    fprintf('    v_%d = %.8f V,  f(t_%d, v_%d) = %.6f V/s  =>  v_%d = %.8f V\n', ...
        i - 1, vi, i - 1, i - 1, k1, i, v_eul(i + 1));
end
fprintf('  >> Euler Voltage at t = 0.00004 s: v = %.8f V\n\n', v_eul(end));

%% Part (b): Second-Order Runge-Kutta (RK2) Methods (Heun, Midpoint, Ralston)
fprintf('--- PART (b): RK2 Methods (Heun''s, Midpoint, and Ralston''s) ---\n\n');

% 1. Heun's Method (a1 = 1/2, a2 = 1/2, p1 = 1, q11 = 1)
fprintf('[1] Heun''s Method (a1 = 1/2, a2 = 1/2, p1 = 1, q11 = 1):\n');
t_heun = zeros(N_step + 1, 1);
v_heun = zeros(N_step + 1, 1);
t_heun(1) = t0;
v_heun(1) = v0;

for i = 1:N_step
    ti = t_heun(i);
    vi = v_heun(i);
    k1 = rectifier_rhs(ti, vi, C);
    k2 = rectifier_rhs(ti + h, vi + k1 * h, C);
    v_heun(i + 1) = vi + (0.5 * k1 + 0.5 * k2) * h;
    t_heun(i + 1) = ti + h;
    
    fprintf('  Step %d: k1 = %12.4f,  k2 = %10.4f  =>  v(%.5f) = %.8f V\n', ...
        i, k1, k2, t_heun(i + 1), v_heun(i + 1));
end
fprintf('  >> Heun''s Voltage at t = 0.00004 s: v = %.8f V\n\n', v_heun(end));

% 2. Midpoint Method (a1 = 0, a2 = 1, p1 = 1/2, q11 = 1/2)
fprintf('[2] Midpoint Method (a1 = 0, a2 = 1, p1 = 1/2, q11 = 1/2):\n');
t_mid = zeros(N_step + 1, 1);
v_mid = zeros(N_step + 1, 1);
t_mid(1) = t0;
v_mid(1) = v0;

for i = 1:N_step
    ti = t_mid(i);
    vi = v_mid(i);
    k1 = rectifier_rhs(ti, vi, C);
    k2 = rectifier_rhs(ti + 0.5 * h, vi + 0.5 * k1 * h, C);
    v_mid(i + 1) = vi + k2 * h;
    t_mid(i + 1) = ti + h;
    
    fprintf('  Step %d: k1 = %12.4f,  k2 = %10.4f  =>  v(%.5f) = %.8f V\n', ...
        i, k1, k2, t_mid(i + 1), v_mid(i + 1));
end
fprintf('  >> Midpoint Voltage at t = 0.00004 s: v = %.8f V\n\n', v_mid(end));

% 3. Ralston's Method (a1 = 1/3, a2 = 2/3, p1 = 3/4, q11 = 3/4)
fprintf('[3] Ralston''s Method (a1 = 1/3, a2 = 2/3, p1 = 3/4, q11 = 3/4):\n');
t_ral = zeros(N_step + 1, 1);
v_ral = zeros(N_step + 1, 1);
t_ral(1) = t0;
v_ral(1) = v0;

for i = 1:N_step
    ti = t_ral(i);
    vi = v_ral(i);
    k1 = rectifier_rhs(ti, vi, C);
    k2 = rectifier_rhs(ti + 0.75 * h, vi + 0.75 * k1 * h, C);
    v_ral(i + 1) = vi + ((1.0 / 3.0) * k1 + (2.0 / 3.0) * k2) * h;
    t_ral(i + 1) = ti + h;
    
    fprintf('  Step %d: k1 = %12.4f,  k2 = %10.4f  =>  v(%.5f) = %.8f V\n', ...
        i, k1, k2, t_ral(i + 1), v_ral(i + 1));
end
fprintf('  >> Ralston''s Voltage at t = 0.00004 s: v = %.8f V\n\n', v_ral(end));

%% Fine-Grid Reference Trajectory (h_ref = 1e-8 s) for Engineering Stiffness Analysis
N_ref = 4000;
h_ref = t_end / N_ref;
t_ref = zeros(N_ref + 1, 1);
v_ref = zeros(N_ref + 1, 1);
for i = 1:N_ref
    ti = t_ref(i);
    vi = v_ref(i);
    k1 = rectifier_rhs(ti, vi, C);
    k2 = rectifier_rhs(ti + 0.5 * h_ref, vi + 0.5 * h_ref * k1, C);
    k3 = rectifier_rhs(ti + 0.5 * h_ref, vi + 0.5 * h_ref * k2, C);
    k4 = rectifier_rhs(ti + h_ref, vi + h_ref * k3, C);
    v_ref(i + 1) = vi + (h_ref / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4);
    t_ref(i + 1) = ti + h_ref;
end
v_true = v_ref(end);

fprintf('--- Summary Table at t = 0.00004 s (h = 0.00002 s) ---\n');
fprintf('  Charging Time Constant tau = R * C = 0.04 * 150e-6 = 6.0e-6 s (6 us < h = 20 us!)\n');
fprintf('  High-Resolution Reference v(0.00004) = %.8f V\n\n', v_true);
fprintf('%-22s %-16s %-16s %-16s\n', 'Method', 'v(0.00002) [V]', 'v(0.00004) [V]', '|Error vs Ref| [V]');
fprintf('--------------------------------------------------------------------------\n');
fprintf('%-22s %-16.6f %-16.6f %-16.6f\n', 'Euler''s Method', v_eul(2), v_eul(3), abs(v_true - v_eul(3)));
fprintf('%-22s %-16.6f %-16.6f %-16.6f\n', 'RK2 Heun''s Method', v_heun(2), v_heun(3), abs(v_true - v_heun(3)));
fprintf('%-22s %-16.6f %-16.6f %-16.6f\n', 'RK2 Midpoint Method', v_mid(2), v_mid(3), abs(v_true - v_mid(3)));
fprintf('%-22s %-16.6f %-16.6f %-16.6f\n\n', 'RK2 Ralston''s Method', v_ral(2), v_ral(3), abs(v_true - v_ral(3)));

%% Visualization
figure('Name', 'Problem 3: Rectifier Capacitor ODE', 'Position', [100, 100, 1080, 430], 'Color', 'w');

subplot(1, 2, 1);
plot(t_ref * 1e6, v_ref, 'k-', 'LineWidth', 2.2); hold on;
plot(t_eul * 1e6, v_eul, 'r-o', 'LineWidth', 1.6, 'MarkerSize', 7);
plot(t_heun * 1e6, v_heun, 'b-s', 'LineWidth', 1.6, 'MarkerSize', 7);
plot(t_mid * 1e6, v_mid, 'm-d', 'LineWidth', 1.6, 'MarkerSize', 7);
plot(t_ral * 1e6, v_ral, 'g-^', 'LineWidth', 1.8, 'MarkerSize', 7);
grid on;
xlabel('Time t [\mus]');
ylabel('Capacitor Voltage v(t) [V]');
title('Capacitor Charging Trajectories (h = 20 \mus vs \tau = 6 \mus)');
legend('Exact Reference', 'Euler', 'RK2 Heun', 'RK2 Midpoint', 'RK2 Ralston', 'Location', 'northwest');

subplot(1, 2, 2);
methods_vals = [v_true, v_eul(3), v_heun(3), v_mid(3), v_ral(3)];
b_chart = bar(methods_vals, 0.55);
b_chart.FaceColor = [0.12, 0.23, 0.54];
set(gca, 'XTickLabel', {'Exact Ref', 'Euler', 'Heun', 'Midpoint', 'Ralston'});
grid on;
ylabel('Computed Voltage v(0.00004) [V]');
title('Comparison of Capacitor Voltage at t = 40 \mus');

fprintf('Problem 3 Complete.\n');

%% ========================================================================
%  First-Principles ODE Right-Hand Side Function (Explicit Conditionals)
%  ========================================================================
function dv = rectifier_rhs(t, v, C)
    % Compute |18 * cos(120 * pi * t)| using explicit if condition
    ac_term = 18.0 * cos(120.0 * pi * t);
    if ac_term < 0.0
        abs_ac = -ac_term;
    else
        abs_ac = ac_term;
    end
    
    % Compute max((abs_ac - 2 - v)/0.04, 0) using explicit if condition
    diode_current = (abs_ac - 2.0 - v) / 0.04;
    if diode_current > 0.0
        rect_current = diode_current;
    else
        rect_current = 0.0;
    end
    
    dv = (1.0 / C) * (-0.1 + rect_current);
end
