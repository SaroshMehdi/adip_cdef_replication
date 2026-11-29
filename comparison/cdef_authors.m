function FR = cdef_authors(image)
% The authors' CDEF (bilityniu/CDEF, demo_img.m, process_image), returning the image instead of saving it.
high_light = BIMEF(image);
MeanG = mean(mean(image(:,:,2))); MeanB = mean(mean(image(:,:,3)));
if MeanG > MeanB, Rgb = color_correct_3C(high_light, 0.5, 0.15); else, Rgb = color_correct_3C(high_light, 1.0, 0.3); end
fusion1 = colorBalance(Rgb, 'underwater'); fusion2 = simple_color_balance(Rgb, 0.01);
if MeanG > MeanB, im_main = im2double(fusion1); else, im_main = im2double(fusion2); end
fusion3 = MTHT(im_main, 10, cb_structure(15, 15, 1), cb_structure(5, 5, 1), 0.1);
fusion4 = IDE(im_main);
II = cat(4, im2double(fusion1), im2double(fusion2), im2double(fusion3), im2double(fusion4));
[h, w, c, n] = size(II); meann = zeros(1, n);
for ii = 1:n, meann(ii) = mean(II(:,:,:,ii), 'all'); end
[~, index] = sort(meann);
dst = zeros(h, w, c, n);
for jj = 1:n, dst(:,:,:,jj) = rgb2ycbcr(II(:,:,:,index(jj))); end
FR = im2uint8(ycbcr2rgb(cdef_fusion(dst, [2 1 1 2])));
end
