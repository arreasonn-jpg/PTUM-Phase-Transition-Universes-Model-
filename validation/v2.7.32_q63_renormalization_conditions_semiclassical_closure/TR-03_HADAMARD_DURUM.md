# Q63 - Hadamard Baslangic Durumu

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Siniflandirma

Q62'nin durum siniflandirmasi dondurulmus referans olarak alindi ve Q63'te
kosidans noktasindaki Lambda^2 katsayisi ile bagimsiz olarak yeniden test
edildi:

| Durum | |beta|^2 (analitik) | Q62 sinifi | Lambda^2 katsayi orani |
|---|---|---|---|
| B0_ADIABATIC_1 | 0 | ADIABATIC_ORDER_FINITE | 1.0000 |
| B2_ADIABATIC_2 | 0 | ADIABATIC_ORDER_FINITE | 0.4982 |
| B5_ADIABATIC_4 | 1.65e-11 | ADIABATIC_ORDER_FINITE | 0.4982 |

B0 orani 1.0000 (kanonik 1/(8 pi^2 a^2) ile uyumlu), B4 orani 0.4982 (Hadamard
olmayan durumda katsayi bozulur). Bu, standart renormalize T_munu'nun yalnizca
Hadamard durumlarda tanimli oldugu kuralini sayisal olarak dogrular.

## Secim

Hesaplamalarda B0 (1. mertebe adiyabatik vakum) kullanildi. Iki Hadamard
ailesi (B0, B2, B5) arasindaki fark sonludur (iraksama yoktur): durum
bagimliligi sonlu parcada kalir, bu fiziksel bir etkidir ve sema ailesinden
ayri raporlanmistir.
