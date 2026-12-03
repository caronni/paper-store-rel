# stage-5 compression lab, page000 of each row (2026-11-08)

bytes per page: measured on page000; whole file: page000 x page count (an extrapolation) unless marked measured.
dots identical: the variant rendered by gs tiff24nc at 600 dpi against the current page000.ps, differing pixels in brackets.

| row | variant | bytes per page | whole file | dots identical | note |
|---|---|---:|---:|---|---|
| cmy | print.pdf now, whole file (measured) | 7,068,003 | 63,612,029 (measured) | reference | 9 pages; images ['/CCITTFaxDecode'] |
| cmy | print-duplex.ps now, whole file (measured) | 14,471,317 | 130,241,856 (measured) | reference | LanguageLevel 2 |
| cmy | ps page000 now (measured) | 14,471,643 | 130,243,425 (measured sum of ps/pageNNN.ps) | reference |  |
| cmy | pdf masks600 ccitt (as sheets_e) | 7,068,702 | 63,618,318 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 5518 B; 4608x6656 /CCITTFaxDecode mask bpc1 2346617 B; 4608x6656 /CCITTFaxDecode mask bpc1 2344675 B; 4608x6656 /CCITTFaxDecode mask bpc1 2369797 B |
| cmy | pdf masks600 flate | 3,819,453 | 34,375,077 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /FlateDecode mask bpc1 3844 B; 4608x6656 /FlateDecode mask bpc1 1266870 B; 4608x6656 /FlateDecode mask bpc1 1264705 B; 4608x6656 /FlateDecode mask bpc1 1281888 B |
| cmy | pdf masks300 ccitt | 5,542,722 | 49,884,498 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 5518 B; 2304x3328 /CCITTFaxDecode mask bpc1 1840188 B; 2304x3328 /CCITTFaxDecode mask bpc1 1840271 B; 2304x3328 /CCITTFaxDecode mask bpc1 1854650 B |
| cmy | pdf masks300 flate | 2,830,516 | 25,474,644 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /FlateDecode mask bpc1 3844 B; 2304x3328 /FlateDecode mask bpc1 940771 B; 2304x3328 /FlateDecode mask bpc1 940646 B; 2304x3328 /FlateDecode mask bpc1 943112 B |
| cmy | pdf idx600 flate | 2,293,025 | 20,637,225 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /FlateDecode mask bpc1 3844 B; 4608x6656 /FlateDecode 7 0 R bpc2 2287375 B |
| cmy | pdf idx300 flate | 1,923,169 | 17,308,521 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /FlateDecode mask bpc1 3844 B; 2304x3328 /FlateDecode 7 0 R bpc2 1917519 B |
| cmy | ps masks300 a85 (LL2) | 3,717,172 | 33,454,548 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy | ps masks600 a85g4 (LL2) | 8,342,478 | 75,082,302 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy | ps masks300 a85g4 (LL2) | 6,760,716 | 60,846,444 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy | ps masks600 a85flate (LL3) | 3,726,838 | 33,541,542 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy | ps masks300 a85flate (LL3) | 3,042,525 | 27,382,725 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy | ps idx600 a85 (LL2) | 9,754,199 | 87,787,791 (extrapolation (page000 x pages)) | yes (0) | Indexed DeviceRGB 2 bit |
| cmy | ps idx300 a85 (LL2) | 2,509,663 | 22,586,967 (extrapolation (page000 x pages)) | yes (0) | Indexed DeviceRGB 2 bit |
| cmy | ps idx600 a85flate (LL3) | 2,885,579 | 25,970,211 (extrapolation (page000 x pages)) | yes (0) | Indexed DeviceRGB 2 bit |
| cmy | ps idx300 a85flate (LL3) | 2,419,647 | 21,776,823 (extrapolation (page000 x pages)) | yes (0) | Indexed DeviceRGB 2 bit |
| cmy | raw 0.000000 0.690196 1.000000 setrgbcolor 600: zlib9 / PNG | 991,796 | 8,926,164 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 866748 B |
| cmy | raw 0.000000 0.690196 1.000000 setrgbcolor 300: zlib9 / PNG | 808,965 | 7,280,685 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 795514 B |
| cmy | raw 0.941176 0.000000 0.752941 setrgbcolor 600: zlib9 / PNG | 980,691 | 8,826,219 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 860806 B |
| cmy | raw 0.941176 0.000000 0.752941 setrgbcolor 300: zlib9 / PNG | 800,837 | 7,207,533 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 784549 B |
| cmy | raw 1.000000 1.000000 0.000000 setrgbcolor 600: zlib9 / PNG | 982,357 | 8,841,213 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 861747 B |
| cmy | raw 1.000000 1.000000 0.000000 setrgbcolor 300: zlib9 / PNG | 801,835 | 7,216,515 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 785176 B |
| cmy | raw strip 600: zlib9 / PNG | 2,439 | 21,951 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 46592 B; PNG 2919 B |
| cmy | raw composite 600: zlib9 / PNG | 2,287,375 | 20,586,375 (extrapolation) | lossless (PNG roundtrip checked) | 2 bit index; raw 7667712 B; PNG 1972002 B (bit depth 2) |
| cmy | raw composite 300: zlib9 / PNG | 1,917,519 | 17,257,671 (extrapolation) | lossless (PNG roundtrip checked) | 2 bit index; raw 1916928 B; PNG 1922975 B (bit depth 2) |
| cmy8 | print.pdf now, whole file (measured) | 4,327,452 | 30,292,163 (measured) | reference | 7 pages; images ['/CCITTFaxDecode', '/FlateDecode'] |
| cmy8 | print-duplex.ps now, whole file (measured) | 31,005,027 | 217,035,192 (measured) | reference | LanguageLevel 2 |
| cmy8 | ps page000 now (measured) | 31,005,205 | 217,036,435 (measured sum of ps/pageNNN.ps) | reference |  |
| cmy8 | pdf cmyk600 (as sheets_e) | 4,327,996 | 30,295,972 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 6083 B; 4608x6656 /FlateDecode /DeviceCMYK bpc1 4320293 B |
| cmy8 | pdf cmyk600 flate | 4,328,028 | 30,296,196 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 6083 B; 4608x6656 /FlateDecode /DeviceCMYK bpc1 4320293 B |
| cmy8 | pdf cmyk300 flate | 3,262,543 | 22,837,801 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 6083 B; 2304x3328 /FlateDecode /DeviceCMYK bpc1 3254808 B |
| cmy8 | pdf idxrgb600 flate | 3,520,134 | 24,640,938 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 6083 B; 4608x6656 /FlateDecode 7 0 R bpc4 3512146 B |
| cmy8 | pdf idxrgb300 flate | 2,916,455 | 20,415,185 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 6083 B; 2304x3328 /FlateDecode 7 0 R bpc4 2908467 B |
| cmy8 | ps cmyk300 hex (LL2) | 7,822,384 | 54,756,688 (extrapolation (page000 x pages)) | yes (0) | DeviceCMYK 4 x 1 bit, as now |
| cmy8 | ps cmyk600 a85 (LL2) | 19,408,970 | 135,862,790 (extrapolation (page000 x pages)) | yes (0) | DeviceCMYK 4 x 1 bit, as now |
| cmy8 | ps cmyk300 a85 (LL2) | 4,924,527 | 34,471,689 (extrapolation (page000 x pages)) | yes (0) | DeviceCMYK 4 x 1 bit, as now |
| cmy8 | ps cmyk600 a85flate (LL3) | 4,428,634 | 31,000,438 (extrapolation (page000 x pages)) | yes (0) | DeviceCMYK 4 x 1 bit, as now |
| cmy8 | ps cmyk300 a85flate (LL3) | 3,668,140 | 25,676,980 (extrapolation (page000 x pages)) | yes (0) | DeviceCMYK 4 x 1 bit, as now |
| cmy8 | ps idxrgb600 a85 (LL2) | 19,409,071 | 135,863,497 (extrapolation (page000 x pages)) | yes (0) | Indexed DeviceRGB 4 bit, colours from the render (input to the PDF) |
| cmy8 | ps idxrgb300 a85 (LL2) | 4,924,628 | 34,472,396 (extrapolation (page000 x pages)) | yes (0) | Indexed DeviceRGB 4 bit, colours from the render (input to the PDF) |
| cmy8 | raw C 600: zlib9 / PNG | 1,153,112 | 8,071,784 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 991524 B |
| cmy8 | raw C 300: zlib9 / PNG | 958,765 | 6,711,355 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 963150 B |
| cmy8 | raw M 600: zlib9 / PNG | 1,153,240 | 8,072,680 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 991531 B |
| cmy8 | raw M 300: zlib9 / PNG | 958,765 | 6,711,355 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 963149 B |
| cmy8 | raw Y 600: zlib9 / PNG | 1,152,957 | 8,070,699 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 990624 B |
| cmy8 | raw Y 300: zlib9 / PNG | 958,765 | 6,711,355 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 963154 B |
| cmy8 | raw K 600: zlib9 / PNG | 3,737 | 26,159 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 3801 B |
| cmy8 | raw K 300: zlib9 / PNG | 951 | 6,657 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 1011 B |
| cmy8 | raw strip 600: zlib9 / PNG | 2,556 | 17,892 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 46592 B; PNG 3088 B |
| cmy8 | raw composite 600: zlib9 / PNG | 3,512,145 | 24,585,015 (extrapolation) | lossless (PNG roundtrip checked) | 4 bit index; raw 15335424 B; PNG 3095064 B (bit depth 4) |
| cmy8 | raw composite 300: zlib9 / PNG | 2,908,467 | 20,359,269 (extrapolation) | lossless (PNG roundtrip checked) | 4 bit index; raw 3833856 B; PNG 3388203 B (bit depth 4) |
| k | print.pdf now, whole file (measured) | 2,755,742 | 49,603,355 (measured) | reference | 18 pages; images ['/CCITTFaxDecode'] |
| k | print-duplex.ps now, whole file (measured) | 7,822,065 | 140,797,166 (measured) | reference | LanguageLevel 2 |
| k | ps page000 now (measured) | 7,822,247 | 140,800,446 (measured sum of ps/pageNNN.ps) | reference |  |
| k | pdf masks600 ccitt (as sheets_e) | 2,755,777 | 49,603,986 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 5457 B; 4608x6656 /CCITTFaxDecode mask bpc1 2748730 B |
| k | pdf masks600 flate | 1,493,065 | 26,875,170 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /FlateDecode mask bpc1 3866 B; 4608x6656 /FlateDecode mask bpc1 1487568 B |
| k | pdf masks300 ccitt | 2,025,439 | 36,457,902 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode mask bpc1 5457 B; 2304x3328 /CCITTFaxDecode mask bpc1 2018392 B |
| k | pdf masks300 flate | 964,676 | 17,364,168 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /FlateDecode mask bpc1 3866 B; 2304x3328 /FlateDecode mask bpc1 959181 B |
| k | ps masks300 hex (LL2) | 2,026,574 | 36,478,332 (extrapolation (page000 x pages)) | yes (0) |  |
| k | ps masks600 a85 (LL2) | 4,924,381 | 88,638,858 (extrapolation (page000 x pages)) | yes (0) |  |
| k | ps masks300 a85 (LL2) | 1,302,109 | 23,437,962 (extrapolation (page000 x pages)) | yes (0) |  |
| k | ps masks600 a85g4 (LL2) | 3,469,243 | 62,446,374 (extrapolation (page000 x pages)) | yes (0) |  |
| k | ps masks300 a85g4 (LL2) | 2,549,352 | 45,888,336 (extrapolation (page000 x pages)) | yes (0) |  |
| k | ps masks600 a85flate (LL3) | 1,456,397 | 26,215,146 (extrapolation (page000 x pages)) | yes (0) |  |
| k | ps masks300 a85flate (LL3) | 1,211,733 | 21,811,194 (extrapolation (page000 x pages)) | yes (0) |  |
| k | raw 0.000 0.000 0.000 1.000 setcmykcolor 600: zlib9 / PNG | 1,152,979 | 20,753,622 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 3833856 B; PNG 991513 B |
| k | raw 0.000 0.000 0.000 1.000 setcmykcolor 300: zlib9 / PNG | 958,765 | 17,257,770 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 958464 B; PNG 963149 B |
| k | raw strip 600: zlib9 / PNG | 2,443 | 43,974 (extrapolation) | lossless (PNG roundtrip checked; zlib exact) | raw 46592 B; PNG 2947 B |

## add-on (lab2.py): cmy8 composite as [/Indexed /DeviceCMYK 15], index = 8C+4M+2Y+K, keeps the CMYK colours

| row | variant | bytes per page | whole file | dots identical | note |
|---|---|---:|---:|---|---|
| cmy8 | ps idxcmyk600 a85 (LL2) | 19,409,104 | 135,863,728 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy8 | pdf idxcmyk600 flate | 3,520,220 | 24,641,540 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode bpc1 6083 B; 4608x6656 /FlateDecode bpc4 3512146 B |
| cmy8 | ps idxcmyk600 a85flate (LL3) | 4,428,768 | 31,001,376 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy8 | ps idxcmyk300 a85 (LL2) | 4,924,661 | 34,472,627 (extrapolation (page000 x pages)) | yes (0) |  |
| cmy8 | pdf idxcmyk300 flate | 2,916,541 | 20,415,787 (extrapolation (page000 x pages)) | yes (0) | 56x6656 /CCITTFaxDecode bpc1 6083 B; 2304x3328 /FlateDecode bpc4 2908467 B |
| cmy8 | ps idxcmyk300 a85flate (LL3) | 3,668,274 | 25,677,918 (extrapolation (page000 x pages)) | yes (0) |  |

## notes

- pdfwrite writes masks and the DeviceCMYK image under Flate with /DecodeParms <</Predictor 15>> (PNG predictors on bytes); the Indexed images get no predictor. Measured cost of the predictor: cmy C plane 1,266,870 B in the PDF against 991,796 B plain zlib9 at 600 dpi; 940,771 against 808,965 at 300 dpi; cmy8 4,320,293 against 3,512,146 for the same sample bytes as Indexed.
- gate sensitivity checked in gatecheck.log: a one-cell change gives 4 differing pixels at the expected place (cmy, cmy8, k).
- the cmy8 Indexed DeviceRGB lookup holds the colours of this render (gs default ICC CMYK to RGB), not the toner states; Indexed DeviceCMYK keeps the CMYK values and gives the same sizes.
