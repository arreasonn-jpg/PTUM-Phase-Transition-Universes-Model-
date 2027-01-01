# Q64: psi Sektoru Renormalizasyon Grubu, Olcek Bagimsizligi ve
# Kovaryant Kapanis

Kampanya ozeti ve nihai karar: `TR-00_FINAL_RAPOR.md`.
Genel karar: **RG_CONDITIONALLY_CLOSED**.

## Icerik

- `code/ptum_q64_psi_rg.py`: motor (arka plan, W-serisi, mod evolasyonu,
  yogunluk integralleri, beta/olcek analizi, sembolik dogrulama). Onceki
  hicbir motoru import etmez.
- `code/make_reports.py`: bu raporlari, `SHA256SUMS`'i ve EN SON manifesti uretir.
- `evidence/`: 16 JSON kanit dosyasi.
- `TR-00..TR-15`: 16 Turkce rapor.
- Testler depo kokunde: `tests/test_ptum_q64_psi_rg_scale_independence.py`.

## Calistirma sirasi (onemli)

    python3 code/ptum_q64_psi_rg.py        # kanit JSON'lari
    python3 code/make_reports.py           # raporlar + SHA256SUMS + manifest
    python3 -m pytest tests/test_ptum_q64_psi_rg_scale_independence.py -q

Motoru raporlardan SONRA degistirmek manifesti gecersiz kilar.

## Kapsam sinirlari

- Kanonik mu_R ZORLANMADI; psi sektorune olcek atanmadi.
- Nokta-ayirma yapilmadi; pencere YOK (Lambda/Hcal = 94.6 < 100).
- Kucuk enerji orani geri-tetikleme ihmalinin kaniti sayilmadi.
- Hesaplanamayan katsayilar sifirla doldurulmadi.
- Q63 yeniden uretimi AYNI sayisal sema ile yapildi; bagimsiz sema degildir.
