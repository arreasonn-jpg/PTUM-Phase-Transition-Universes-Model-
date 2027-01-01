# Q62 - Kovaryant Hadamard Yeniden Normalizasyonu, Noktasal Ayirma ve
# Bagimsiz UV Kapanis Kampanyasi (v2.7.31)

Bu paket PTUM psi-sektorunun kuantum UV kapanisini BAGIMSIZ iki motorla inceler.
Sonuc: **KOSULLU KAPALI** (kanonik olarak kapali degil).

## Ana sonuclar
- Q61'in 1.79 ussu ve Lambda^2 artigi YENIDEN URETILMEDI; kaynagi faz cozunurlugu
  ve cift-hassasiyet hane butcesidir.
- Hadamard yerel katsayilari bagimsiz olarak dogrulandi (c4: 1.0000251, c2/c4: 0.996049,
  <psi^2> c2: 0.996819).
- Sonlu kisim semaya baglidir ve tek basina belirlenemez (c0 belirsizligi 125%).
- Kovaryant korunum 8. mertebe semasinda 2.4e-3 mertebesinde saglaniyor.
- B1/B3/B4 NON_HADAMARD (analitik kanit), B0/B2/B5 yalnizca ADIYABATIK MERTEBE SONLU.
- Geri tepme: BACKREACTION_NOT_ESTABLISHED.

## Icerik
- `code/ptum_q62_covariant_hadamard.py` - iki motor, tum sayisal kampanya
- `code/make_reports.py` - bu raporlari ve manifesti uretir
- `evidence/*.json` - ham kanit (15 dosya)
- `tests/test_ptum_q62_covariant_hadamard_uv_closure.py` (repo kokunde `tests/`)

Raporlar:
- `TR-01_YONETICI_OZET.md`
- `TR-02_Q61_PROBLEM_DEVIRI.md`
- `TR-03_HADAMARD_TURETMESI.md`
- `TR-04_ADIYABATIK_CIKARMA.md`
- `TR-05_IKI_MOTOR_KARSILASTIRMA.md`
- `TR-06_B0_B5_SINIFLANDIRMA.md`
- `TR-07_UV_YAKINSAMA_KESME.md`
- `TR-08_KARSI_TERIMLER_RENORM_KOSULLARI.md`
- `TR-09_KOVARYANT_KORUNUM.md`
- `TR-10_PHI_GERI_TEPMESI.md`
- `TR-11_KANONIK_BENCHMARK_AYRIMI.md`
- `TR-12_SINIRLAR_KONTROLLER.md`
- `TR-13_Q63_DARBOGAZI.md`

## Calistirma
```
python3 code/ptum_q62_covariant_hadamard.py   # ~90 s
python3 code/make_reports.py                  # raporlar + manifest
python3 -m pytest tests/test_ptum_q62_covariant_hadamard_uv_closure.py
```

Manifest (`SHA256SUMS`, `Q62_MANIFEST.json`) EN SON yazilir ve kendisini icermez.
