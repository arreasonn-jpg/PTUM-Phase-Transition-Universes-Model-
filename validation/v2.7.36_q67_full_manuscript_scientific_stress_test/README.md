# Q67 - PTUM tam makale bilimsel stres testi ve gelisim hazirlik denetimi

Hukum: **KISMI DOGRULAMA**. Guven: YUKSEK (niceliksel cekirdek) / ORTA (makale duzeyi iddia).

Kontroller: 82/82 ; olgunluk 125/252.

## Calistirma

```
cd v2.7.36_q67_full_manuscript_scientific_stress_test
python3 code/ptum_q67_manuscript_audit.py
python3 code/make_reports.py
```

Ilk komut main.tex'i okur ve evidence/ altina 15 JSON yazar (~2 dakika; S5 Mukhanov-Sasaki entegrasyonu zamanin buyuk kismini alir). Ikinci komut raporlari, SHA256SUMS ve Q67_MANIFEST.json uretir.

## Raporlar

- TR-00_OZET.md
- TR-01_PROVENANCE.md
- TR-02_ENVANTER.md
- TR-03_MATEMATIK.md
- TR-04_ARKA_PLAN.md
- TR-05_YARI_KLASIK.md
- TR-06_PERTURBASYON.md
- TR-07_GOZLEM.md
- TR-08_FALSIFIKASYON.md
- TR-09_HATA_DEFTERI.md
- TR-10_OLGUNLUK.md
- TR-11_BAGIMLILIK.md
- TR-12_YENI_PROBLEMLER.md
- TR-13_YOL_HARITASI.md
- TR-14_ONERI_DIFF.md
- TR-15_KONTROL_TABLOSU.md

## Sinirlar

- main.tex degistirilmedi; oneriler yalnizca evidence/Q67_PROPOSED_main.tex.diff dosyasindadir.
- MuKhanov-Sasaki entegrasyonu makalenin kendi ayarlarini (NT=80, N_*=55, pencere 1e-4..1 Mpc^-1) kullanir; bu ayarlar makale metninde varsayim olarak isaretlenmistir.
- Bu denetim bir olabilirlik (likelihood) analizi degildir.
