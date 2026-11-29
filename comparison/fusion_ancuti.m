function out = fusion_ancuti(im)
% Ancuti et al. (TIP 2018) colour balance and fusion, as in the main.m of
% bilityniu/underimage-fusion-enhancement, without its figures and metrics.
% Returns the fused image as main.m computes it.
im1 = redCompensate(im, 5);
im2 = simple_color_balance(im1);
input1 = gammaCorrection(im2, 1, 1.2);
input2 = sharp(im2);
lab1 = rgb_to_lab(input1);
lab2 = rgb_to_lab(input2);
R1 = double(lab1(:, :, 1) / 255);
R2 = double(lab2(:, :, 1) / 255);
WL1 = abs(imfilter(R1, fspecial('Laplacian'), 'replicate', 'conv'));
WL2 = abs(imfilter(R2, fspecial('Laplacian'), 'replicate', 'conv'));
WS1 = saliency_detection(input1);
WS2 = saliency_detection(input2);
WSat1 = Saturation_weight(input1);
WSat2 = Saturation_weight(input2);
[W1, W2] = norm_weight(WL1, WS1, WSat1, WL2, WS2, WSat2);
level = 3;
Weight1 = gaussian_pyramid(W1, level);
Weight2 = gaussian_pyramid(W2, level);
c1 = cell(1, 3); c2 = cell(1, 3);
for c = 1:3
    c1{c} = laplacian_pyramid(double(input1(:, :, c)), level);
    c2{c} = laplacian_pyramid(double(input2(:, :, c)), level);
end
out = zeros(size(input1));
for c = 1:3
    fused = cell(1, level);
    for i = 1:level
        fused{i} = Weight1{i} .* c1{c}{i} + Weight2{i} .* c2{c}{i};
    end
    out(:, :, c) = pyramid_reconstruct(fused);
end
end
