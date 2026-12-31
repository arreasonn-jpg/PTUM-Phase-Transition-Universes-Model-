# Q63 - p_ren

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Deger

Adiyabatik mertebe 8, Lambda=4096, N dugumleri:

| N | rho_ren | p_ren | rho+p | <psi^2>_ren |
|---|---|---|---|---|
| 0.60 | 0.339111 | 8.497108 | 8.836220 | -0.001061 |
| 0.80 | -1.068665 | -1.671097 | -2.739761 | 4.97441e-05 |
| 0.90 | -0.133530 | -2.745808 | -2.879337 | 3.89690e-04 |
| 1.00 | 0.440067 | -1.284874 | -0.844807 | 2.77572e-04 |
| 1.10 | 0.420479 | 0.350635 | 0.771113 | 1.95069e-05 |
| 1.20 | 0.115559 | 0.939226 | 1.054785 | -1.30358e-04 |
| 1.40 | -0.167176 | 0.022580 | -0.144596 | -3.30707e-05 |

p_ren sonludur ve N'e bagimlidir; denklem durumu (p = w rho) sabit degildir.

## Eksik

p_ren icin **bagimsiz noktasal ayirma dogrulamasi yoktur**: kappa^4/uzaysal
turev kanali noktasal ayirma motorunda kurulmadi (r-uzayinda limit
kurulamadigi icin). Bu nedenle p_ren satiri KISMI'dir.

## Durum

KISMI.
