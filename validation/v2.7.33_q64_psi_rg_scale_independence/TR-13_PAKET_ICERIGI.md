# TR-13 Paket Icerigi (Bolum XIII)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Dosya listesi

| Dosya | Bayt |
|---|---|
| Q64_MANIFEST.json | 5929 |
| README.md | 1247 |
| SHA256SUMS | 3263 |
| TR-00_FINAL_RAPOR.md | 7882 |
| TR-01_KAYNAK_DENETIMI.md | 2503 |
| TR-02_DALLANMA.md | 1332 |
| TR-03_BETA_FONKSIYONLARI.md | 2461 |
| TR-04_KARISIK_SEKTOR.md | 2150 |
| TR-05_OLCEK_BAGIMSIZLIGI.md | 2134 |
| TR-06_SONLU_KARSI_TERIMLER.md | 2150 |
| TR-07_NOKTASAL_AYIRMA_PENCERESI.md | 1629 |
| TR-08_KORUNUM.md | 1654 |
| TR-09_GERI_TETIKLEME.md | 1335 |
| TR-10_Q63_YENIDEN_URETIM.md | 1957 |
| TR-11_TESTLER.md | 2451 |
| TR-12_KARAR_MATRISI.md | 6249 |
| TR-13_PAKET_ICERIGI.md | 2514 |
| TR-14_DALLANMA_GUNLUGU.md | 1715 |
| TR-15_KALANLAR_Q65.md | 1641 |
| code/make_reports.py | 38996 |
| code/ptum_q64_psi_rg.py | 83760 |
| evidence/Q64_BACKREACTION.json | 1207 |
| evidence/Q64_BETA_FUNCTIONS.json | 3289 |
| evidence/Q64_CHECKS.json | 9794 |
| evidence/Q64_CONSERVATION.json | 1527 |
| evidence/Q64_DAL_D.json | 1776 |
| evidence/Q64_DECISION_MATRIX.json | 2546 |
| evidence/Q64_FINITE_COUNTERMS.json | 3678 |
| evidence/Q64_MIXED_SECTOR.json | 803 |
| evidence/Q64_POINT_SPLITTING_WINDOW.json | 1917 |
| evidence/Q64_PROVENANCE.json | 2366 |
| evidence/Q64_Q63_REPRODUCTION.json | 3044 |
| evidence/Q64_SCALE_FAMILIES.json | 3929 |
| evidence/Q64_SCALE_INDEPENDENCE.json | 6162 |
| evidence/Q64_SOURCE_AUDIT.json | 7326 |
| evidence/Q64_SUMMARY.json | 2480 |
| evidence/Q64_SYMBOLIC_CHECK.json | 707 |

## 2. Teslim adimlari (12 adim)

1. Onceki paketlerin (Q58-Q63) manifestleri dogrulanir -> kapsam disi birakilir.
2. main.tex sha256 kaydedilir (degismemeli).
3. Bolum III kaynak denetimi (10 girdi) yazilir.
4. Bolum III dallanmasi (A3 + B) gerekcelendirilir.
5. Bolum IV beta denemesi + Dal C -> Dal D.
6. Bolum V olcek bagimsizligi (Dal E) ve vakum karsi-terimi.
7. Bolum VI nokta-ayirma penceresi yeniden turetilir (Dal G).
8. Bolum VII 24 satirlik etiket tablosu.
9. Bolum VIII iz kimligi + kalinti + Q62 uyusmazligi.
10. Bolum IX zincir (Dal L) ve kucuk oran uyarisi.
11. Bolum X Q63 yeniden uretimi (sinirlamasi ile).
12. Bolum XI-XIV testler, matris, paket icerigi, nihai rapor, SHA256SUMS ve
    manifest (EN SON).

## 3. Manifest kurali

Q64_MANIFEST.json EN SON yazilir; kendisini ve SHA256SUMS'i ICERMEZ. Paketin
kendi SHA256SUMS'i kendi manifestini dogrulamaz (oz-referans bug'i).
