function run_methods(methods, list, outname, shard, nshards)
% Run other methods' published MATLAB code on the figure images
% (comparison/figure_images.csv) and save PNGs to outputs/cmp_<method>/<dataset>/.
% Each method is called the way its own demo script calls it, with the
% authors' default settings. Run from the project root:
%   matlab -batch "addpath('comparison'); run_methods()"
root = pwd;
repos = fullfile(root, 'comparison', 'repos');
M = struct( ...
  'fusion', {{fullfile(repos, 'underimage-fusion-enhancement'), @(im, p) fusion_ancuti(im)}}, ...
  'bruie',  {{fullfile(repos, 'Bayesian-Retinex-Underwater-Enhancement'), @bruie}}, ...
  'untv',   {{fullfile(repos, 'UNTV', 'UNTV-Code'), @untv}}, ...
  'tebcf',  {{fullfile(repos, 'TEBCF_tgrs', 'TEBCF_tgrs', 'method'), @(im, p) TEBCF(im)}}, ...
  'mlle',   {{fullfile(repos, 'MMLE_code', '2022-MLLE', 'Method'), @(im, p) LACE(LACC(im))}}, ...
  'mcla',   {{[fullfile(repos, 'MCLA_code'), pathsep, fullfile(root, 'comparison', 'shims')], @(im, p) MCLA(im)}}, ...
  'hfm',    {{fullfile(repos, 'HFM', 'functions'), @(im, p) HFM(double(im) / 255)}}, ...
  'wwpf',   {{fullfile(repos, 'WWPF_code', 'unzipped', '2023-WWPE', 'Method'), @(im, p) uint8(WWF(AMCC(im)))}}, ...
  'icsp',   {{genpath(fullfile(repos, 'ICSP')), @icsp}}, ...
  'cdef_authors', {{[fullfile(repos, 'CDEF', 'lib'), pathsep, fullfile(repos, 'CDEF', 'EF'), pathsep, fullfile(repos, 'CDEF', 'IDE')], @(im, p) cdef_authors(im)}});
if nargin < 1, methods = fieldnames(M)'; end
if nargin < 2, list = 'figure_images.csv'; end
jobs = readcell(fullfile(root, 'comparison', list), 'Delimiter', ',');
if nargin < 3, outname = ''; end             % output folder name instead of cmp_<method>
if nargin < 5, shard = 1; nshards = 1; end   % split the list over several MATLAB processes
jobs = jobs(shard:nshards:end, :);
for m = methods
    name = m{1}; spec = M.(name); folder = spec{1}; fn = spec{2};
    addpath(folder, fullfile(root, 'comparison'));
    if strcmp(name, 'hfm'), cd(fullfile(repos, 'HFM')); end  % HFM adds its own subfolder relative to its folder, as main.m runs
    folder_name = ['cmp_', name]; if ~isempty(outname), folder_name = outname; end
    log = fopen(fullfile(root, 'comparison', sprintf('log_%s_%d.txt', folder_name, shard)), 'w');
    for j = 1:size(jobs, 1)
        [~, stem] = fileparts(jobs{j, 2});
        out_dir = fullfile(root, 'outputs', folder_name, jobs{j, 1});
        if ~exist(out_dir, 'dir'), mkdir(out_dir); end
        target = fullfile(out_dir, [stem, '.png']);
        if exist(target, 'file'), continue; end
        try
            im = imread(jobs{j, 2});
            t = tic; out = fn(im, jobs{j, 2}); s = toc(t);
            imwrite(to_uint8(out), target);
            fprintf(log, '%s,%s,%.2f\n', jobs{j, 1}, stem, s);
        catch err
            fprintf(log, '%s,%s,ERROR %s\n', jobs{j, 1}, stem, strrep(err.message, newline, ' '));
        end
    end
    fclose(log);
    cd(root); rmpath(folder); clear functions;  % repos share function names (boxfilter, guidedfilter, ...)
    fprintf('done %s\n', name);
end
end

function out = to_uint8(x)
if isa(x, 'uint8'), out = x; return; end
x = double(x);
if max(x(:)) > 3, x = x / 255; end  % some methods return 0-255 doubles; 0-1 results can overshoot past 1.5
out = im2uint8(min(max(x, 0), 1));
end

function out = bruie(im, ~)
% As demo_bayesian_retinex_varational_enhancement.m.
img = double(color(double(im), 2.5));
lab = applycform(uint8(img), makecform('srgb2lab'));
[R, L] = retinex_variationa_enhancement(img, lab(:, :, 1));
[R2, L2] = Gamma_correction(R, L);
lab(:, :, 1) = L2 .* R2;
out = cast(applycform(lab, makecform('lab2srgb')), 'uint8');
end

function out = untv(~, path)
% As Demo.m (kernel size 13); UNTV reads the file itself.
[~, out] = UNTV(path, 13);
end

function out = icsp(im, path)
% As main.m, with its parameter values.
[~, n, e] = fileparts(path);
ul = ICSP(double(im) ./ 256, [n, e], 67, 8, -15, 1.2, 0.6, 0.15);
out = uint8(ul * 256.0);
end
