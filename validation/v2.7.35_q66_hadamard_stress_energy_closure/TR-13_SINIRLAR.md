# TR-13 - Sinirlar, yapilmayanlar ve yeniden uretim

## Kontrol durumu

  Motor kontrolleri: 58/58 gecti (basarisiz: 0)

## Bu paketin YAPMADIKLARI

  - 2-ilmek katsayisi turetmedi (S9: PARTIAL).
  - Sonlu renormalizasyon kosulunu SECMEDI (S8: bulunamadi).
  - Phi geri tepmesinin gozlemlenebilir etkisini (n_s, r) hesaplamadi.
  - Kuantum durumunu (vakum secimini) fiziksel olarak gerekcelendirmedi;
    yalnizca Hadamard sinifini kullandi.
  - Egri uzayda sayisal mod toplami YAPMADI: S4 modeli duz uzay, xi=0;
    egrilik etkileri S2/S3'te sembolik olarak ele alindi.
  - Q62/Q63/Q64/Q65 artiklarini ORTALAMADI; her birini ayri raporladi.

## Sayisal guvenilirlik notlari

  - Renormalize rho bu pencerede ~1e-10 m_psi^4 (makine gurultusu) iken
    <psi^2>_ren ~5e-10 m_psi^2'dir; bu iki niceligin gurultu tabanlari
    FARKLIDIR (Lambda^4 ve Lambda^2 cikarmalari). Bu yuzden rho_ren'in
    'gercekten sifir' oldugu degil, 'gurultu tabaninin altinda' oldugu
    soylenebilir.
  - Aktarim kimliginin renormalize versiyonu bu gurultu tabaninda TEST
    EDILEMEZ (C35c); klasik versiyon 1e-4 ile dogrulandi (C35).

## Yeniden uretim

  /tmp/q62venv/bin/python code/ptum_q66_hadamard_emt.py    # kanit JSONlari
  /tmp/q62venv/bin/python code/make_reports.py              # raporlar + manifest
  python -m pytest tests/test_ptum_q66_hadamard_stress_energy_closure.py

  Manifest EN SON uretilir ve kendini DISLAR (SHA256SUMS dahil).
