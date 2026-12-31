# TR-06 - Mukhanov-Sasaki mod entegrasyonu (S5)

Pencere: k/k_piv in [2.000e-03, 2.000e+01], N_f = N_*+12, q0 = 500.
z''/z Stewart-Lyth ifadesi ile sayisal turev arasindaki en buyuk bagil sapma: 1.1e-09.

| lambda | tilt (pivot) | n_s^HF | fark | alpha | resid | P/As | makale farki |
|---|---|---|---|---|---|---|---|
| 0.020 | 0.958481 | 0.958086 | +3.95e-04 | -6.64e-04 | 9.6e-05 | 1.029 | +3.48e-04 |
| 0.050 | 0.956974 | 0.956458 | +5.16e-04 | -7.24e-04 | 1.1e-04 | 1.032 | +5.09e-04 |
| 0.100 | 0.956998 | 0.956443 | +5.56e-04 | -7.44e-04 | 1.1e-04 | 1.032 | +5.61e-04 |
| 0.200 | 0.957563 | 0.956998 | +5.65e-04 | -7.43e-04 | 1.1e-04 | 1.032 | +5.75e-04 |
| 0.500 | 0.958500 | 0.957941 | +5.58e-04 | -7.29e-04 | 1.1e-04 | 1.032 | +5.70e-04 |
| 1.000 | 0.959138 | 0.958588 | +5.50e-04 | -7.17e-04 | 1.1e-04 | 1.031 | +5.62e-04 |
| 2.000 | 0.959670 | 0.959129 | +5.42e-04 | -7.06e-04 | 1.1e-04 | 1.031 | +5.54e-04 |
| 5.000 | 0.960225 | 0.959692 | +5.33e-04 | -6.94e-04 | 1.1e-04 | 1.030 | +5.45e-04 |

Tilt farki 3.95e-4 .. 5.65e-4 ; makale 3.5e-4 .. 5.7e-4.

Bosluk analizi: (a) pencere merkezine gore fit ~1.1e-3 kaydirir; (b) birinci-mertebe baslangic kosulu tilt'i 1.6e-3 kaydirir. Iki etki de makalenin Q0=500->1000 testiyle yakalanmaz.
