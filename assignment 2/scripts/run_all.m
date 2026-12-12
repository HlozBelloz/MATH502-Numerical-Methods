%% MATH502: Numerical Methods - Assignment 2
% Master Script: Runs Problems 1 through 5
% Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)
% German University in Cairo (GUC)

clear; clc; close all;

fprintf('========================================================================\n');
fprintf('MATH502: Numerical Methods - Assignment 2 Master Runner\n');
fprintf('Students: Mazen Altelbany (64-12371) & Yahia Talaat (64-3581)\n');
fprintf('========================================================================\n\n');

fprintf('>>> Running Problem 1: Smoothly Windowed Spectrum Envelope Derivatives...\n');
run('Problem1_Spectrum_Derivatives.m');

fprintf('\n>>> Running Problem 2: Photometric Stereo Surface Shape LSE...\n');
run('Problem2_Surface_Shape_LSE.m');

fprintf('\n>>> Running Problem 3: Rectifier Power Supply Capacitor ODE (Euler & RK2)...\n');
run('Problem3_Rectifier_Capacitor_ODE.m');

fprintf('\n>>> Running Problem 4: Singular IVP Classical RK4 Solver...\n');
run('Problem4_Singular_IVP_RK4.m');

fprintf('\n>>> Running Problem 5: M/M/1 Two-Path Network Delay Optimization...\n');
run('Problem5_Network_Delay_Optimization.m');

fprintf('\nNote: Problem 6 is to be announced 5 days before the deadline (Dec 15).\n');
fprintf('All Assignment 2 scripts (Problems 1-5) completed successfully.\n');
