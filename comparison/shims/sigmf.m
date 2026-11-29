function y = sigmf(x, params)
% Stand-in for the Fuzzy Logic Toolbox's sigmf (not installed here), used by MCLA.
% Same definition as MATLAB's documentation: y = 1 ./ (1 + exp(-a (x - c))), params = [a c].
y = 1 ./ (1 + exp(-params(1) .* (x - params(2))));
end
