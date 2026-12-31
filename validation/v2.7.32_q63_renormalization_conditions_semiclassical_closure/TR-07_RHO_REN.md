# Q63 - rho_ren

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Deger ve yakinsama

Mertebe 8, Lambda=8192: rho_ren = 0.441406 (Q62 referansi 0.441467, rel fark 1.38e-04).

Mertebe merdiveni (Lambda=8192): 4 -> 0.429321, 6 -> 0.440857, 8 -> 0.441406. Buyuk Lambda'da
mertebe-4 ve mertebe-8 0.0274 oraninda ortusur; ussu-4 sinif artefakti elenmistir.

## Sema aileleri

| Aile | mu_R [GeV] | rho_ren |
|---|---|---|
| R1 | 1.00e+16 | 8.61196e+05 |
| R2 | 1.00e+13 | 1.90234e+05 |
| R3 | 1.41e+12 | 0.441406 |

Sema yayilimi rel = 1.520e+06. Mertebe ailesi (6 vs 8) ise yakinsaktir. Iki sema
boyutu ayridir: mertebe (ayirma derinligi) yakinsiyor, olcek (mu_R)
yakinsamiyor.

## Durum

KOSULLU_KAPANDI.
