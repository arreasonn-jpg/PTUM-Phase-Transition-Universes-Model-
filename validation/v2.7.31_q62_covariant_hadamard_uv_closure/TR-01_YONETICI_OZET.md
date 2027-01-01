# TR-01 YONETICI OZET (Q62)
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## Ana karar

**Q62 sonucu: CONDITIONALLY_CLOSED** (kanonik olarak kapali DEGIL).

Kosullar (hepsi saglanmadan sonuc gecerli degildir):

- durum sonlu mertebe adiyabatik vakuum sinifinda (B0/B2/B5); B1/B3/B4 HARIC
- gecerlilik bolgesi: Lambda >= 10 m_eff = 764.5 mu
- faz cozunurlugu: adim basina kappa*deta <= 0.4 (n >= 2.5 Lambda deta)
- hassasiyet: clongdouble (~1e-19) gerekli; cift hassasiyet Lambda>1e4 mu'de yetersiz
- cikarma mertebesi >= 6 (4. mertebe semasinda korunum O(1) ihlal edilir)
- sonlu kisim icin renormalizasyon kosulu (mu_R + sonlu sabitler) GEREKLI
- noktasal ayirma limiti sayisal olarak kurulmadi
- geri tepme iddiasi icin renormalize stres-tensoru kapanisi GEREKLI (yok)

Arastirma sorusu: PTUM psi-sektoru icin kovaryant Hadamard yeniden normalizasyonu saglanabilir mi? -> KOSULLU EVET: UV iraksamalari sonlu mertebede cikarilabilir ve cikarma hem Lambda hem mertebe bakimindan yakinsar; ancak sonlu kisim kanonik olarak belirlenemez ve noktasal ayirma/geri tepme kapanisi yoktur.

- UV yakinsamasi: yeterli faz cozunurlugu ve ~1e-19 hassasiyetle, 6. ve 8. mertebe adiyabatik cikarma sonrasi rho_ren Lambda'dan BAGIMSIZ hale gelir (ust = -3.2744e-04 ve -3.5400e-04; Q61'in 1.79 ussu YENIDEN URETILMEDI).
- Q61'de bildirilen 'Lambda^2 artigi' engelinin kaynagi yapisal degil NUMERIKSELDIR: (i) faz cozunurlugu (adim basina kappa*deta > 0.4) ve (ii) cift hassasiyette Lambda^4 ~ 1e13 iken sonlu kismin 14 hane altinda kalmasi. n1=700 -> n1=1400 gecisi Lambda=16384'te sonucu 52.2% kaydiriyor; yeterli cozunurlukte 16384 ile 8192 arasindaki fark 1.19%.
- Hadamard yerel yapisi bagimsiz olarak (Motor B, mod-mod WKB kullanmadan) dogrulandi: fit edilen Lambda^4 katsayisi analitik 1/(16 pi^2 a^4) ile 1.0000251 oraninda, c2/c4 orani analitik (a^2 m^2 + Hcal^2) tahminiyle 0.996049 oraninda, <psi^2> Lambda^2 katsayisi 1/(8 pi^2 a^2) ile 0.996819 oraninda uyusuyor.
- Buna karsilik SONLU kismi tek basina belirlemek MUMKUN DEGIL: ln Lambda ile sabit terim, sonlu kesme penceresinde dejeneredir (c0 belirsizligi 125%). Bu bir kusur degil, yeniden normalizasyon kosulu gerekliliginin sayisal ifadesidir.
- Kovaryant korunum: ciplak seviyede |3H(rho+p)| olceginde 3.2e-04; 8. mertebe yeniden normalizasyondan sonra kutle kaynagi cikarilinca 2.4e-03 (4. mertebe semasinda O(1) ihlal: 5.44).
- Durum siniflandirmasi: B1, B3, B4 NON_HADAMARD (B1/B3/B4 icin analitik |beta|^2(UV) sirasiyla 1, 0.125, 0.25 - tum mertebeler icin kanit); B0, B2, B5 yalnizca ADIYABATIK MERTEBE SONLU.
- Geri tepme: BACKREACTION_NOT_ESTABLISHED (renormalize stres-tensoru kapanisi ve Yeniden-Normalizasyon kosulu yok; kucuk rho_ren/rho_bg orani tek basina ihmal gerekcesi olarak KULLANILMADI).

## Kontrol durumu

44/44 kontrol gecti (bkz. TR-12 ve `evidence/Q62_CHECKS.json (sha256 d9632fe9d8a8f820...)`).

## Ana sayilar (ozet)

| buyukluk | deger | birim |
|---|---|---|
| ciplak rho ussu (Lambda^4 testi) | 3.997112 | - |
| 4. mertebe ussu (Lambda<=8192) | 0.004802 | - |
| 8. mertebe ussu (Lambda<=2048, clongdouble) | -3.539974e-04 | - |
| 4. vs 8. mertebe bagil fark | 0.027375 | - |
| 6. vs 8. mertebe bagil fark | 0.001227 | - |
| rho_ren (8. mertebe, Lambda=8192) | 0.441467 | mu^4 |
| <psi^2>_ren (8. mertebe) | 2.775699e-04 | mu^2 |
| durum farki rho(B0-B5), 8. mertebe | 0.449607 | mu^4 |
| Motor B c4/analitik | 1.000025 | - |
| Motor B c0 belirsizligi | 1.245791 | - |
| kp. izgara (dk=2->1) bagil fark | 1.050516e-06 | - |
| kuadratur kurali bagil fark | 1.389392e-06 | - |
| gecerlilik bolgesi alt siniri | 764.529868 | mu |

Kanit: evidence/Q62_SUMMARY.json (sha256 b69696769d301609...) ; evidence/Q62_ENGINE_A_EXTENDED.json (sha256 b7775c415bbface2...) ; evidence/Q62_ENGINE_B_LOCAL_FIT.json (sha256 09720caadf18bdad...)
