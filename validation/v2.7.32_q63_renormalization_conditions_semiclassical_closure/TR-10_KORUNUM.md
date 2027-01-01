# Q63 - Kovaryant Korunum

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Residual

R = Hcal [d rho/dN + 3 (rho + p)], N = 1.0, Lambda = 4096:

| Mertebe | residual (5-nokta) | rel (3 Hcal (rho+p)) | FD farki |
|---|---|---|---|
| 4 | yok | yok | yok |
| 6 | yok | yok | yok |
| 8 | yok | yok | yok |

Lambda olceklemesi: 1024 -> 4096 icin egim 0.008 (mertebe-8 residuali Lambda ile
kuculuyor).

## Ayristirma

| Bilesen | Deger |
|---|---|
| ren8 sonlu residual | 1.199980 |
| FD sayisal hata | 1.541829 |
| mertebe truncation | -0.029166 |
| Phi degisimi | hesaplanmadi (null) |

Kaynak teshisi: order-4 truncation baskin (|R4|/|R6| ~ 175) ve order-8
residuali FD belirsizliginden ayrilamiyor; Lambda olceklemesi de ayirt
edilemiyor. Yani residual **OLCULEMEDI** (sifirdan ayirt edilemiyor). En olasi
kaynak sonlu-mertebe adiyabatik cikarmanin kovaryant olmamasidir; bu bir
teshistir, kanit degildir. Q62'nin -0.095 degeri bu motorla DOGRULANAMADI.
Korunum **KAPANMAMISTIR**: ne fiziksel ihlal ne de korunum gosterilebilir.

Residuali "kucultmek" icin sema degistirilmemis, Phi/psi enerji bolusumu
(Q57.1 A/B) toplam korunumla karistirilmamistir.
